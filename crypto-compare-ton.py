import asyncio
import aiohttp
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from datetime import datetime
from sklearn.linear_model import LinearRegression
from tkinter import Tk, messagebox
from matplotlib.widgets import Button
from collections import deque
import csv
import pandas as pd
import os
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
from statsmodels.tsa.arima.model import ARIMA
import pmdarima as pm
import warnings
from statsmodels.tsa.stattools import adfuller

warnings.filterwarnings("ignore", category=UserWarning, module="statsmodels")


plt.style.use('dark_background')

api_url = "https://min-api.cryptocompare.com/data/price?fsym=TON&tsyms=USD"
csv_file_path = r"C:\Cryptocurrencies Simulation\datasets\ton_prices.csv"
ton_logo_path = r"C:\Cryptocurrencies Simulation\images\ton_logo.png"
color_code = '#4682B4'

root = Tk()
root.withdraw()

# Initialize ARIMA model
arima_model = ARIMA([], order=(5, 1, 0))

# Live data containers
times = deque(maxlen=200)
prices = deque(maxlen=200)

# Function to check stationarity using ADF test
def check_stationarity(data):
    result = adfuller(data)
    p_value = result[1]
    return p_value <= 0.05  # Data is stationary if p-value <= 0.05

async def fetch_ton_price():
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(api_url, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                    if "USD" in data:
                        return data["USD"]
                    else:
                        raise ValueError("No 'USD' field in response.")
                else:
                    raise ValueError(f"Unexpected response status: {response.status}")
    except aiohttp.ClientError as e:
        print(f"Network error: {e}")
        return None
    except asyncio.TimeoutError:
        print("Timeout error: Request to API took too long.")
        return None
    except Exception as e:
        print("Error fetching TON price")
        return None

async def fetch_with_retry():
    retries = 5
    backoff = 2  # Start with a 2-second delay
    for attempt in range(retries):
        price = await fetch_ton_price()
        if price is not None:
            return price
        print(f"Retrying ({attempt + 1}/{retries})...")
        await asyncio.sleep(backoff)
        backoff *= 2  # Exponential backoff
    messagebox.showerror("API Error", "Failed to fetch Binance price after multiple attempts.")
    return None

def save_to_csv():
    if len(prices) > 1:
        previous_price = prices[-2]
        current_price = prices[-1]
        change_indicator = "↑" if current_price > previous_price else "↓" if current_price < previous_price else "→"
    else:
        change_indicator = "→"  # Neutral for the first price point

    with open(csv_file_path, mode='a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow([times[-1], prices[-1], change_indicator])

async def update_plot_async():
    global times, prices, arima_model
    price = await fetch_with_retry()
    if price:
        current_time = datetime.now().strftime('%H:%M:%S')
        times.append(current_time)
        prices.append(price)

        # Check if data is stationary before fitting ARIMA
        if len(prices) > 10:  # Ensure enough data points
            try:
                # Convert deque to numpy array for ARIMA
                prices_array = np.array(prices, dtype=float)

                # Check if the data is stationary
                if not check_stationarity(prices_array):
                    print("Data is non-stationary. Applying differencing.")
                    # Apply differencing to make the data stationary
                    prices_array = np.diff(prices_array, n=1)

                # Fit the ARIMA model with differencing if needed
                arima_model = ARIMA(prices_array, order=(5, 1, 0))  # (p=5, d=1, q=0) as an example
                arima_model_fit = arima_model.fit()

                # Predict the next value (silent prediction)
                arima_model_fit.forecast(steps=1)[0]
            except Exception as e:
                print(f"Error retraining ARIMA: {e}")

        # Update plot (same as your original code)
        line.set_data(times, prices)
        if len(times) > 1 and times[0] != times[-1]:
            ax.set_xlim(times[0], times[-1])

        y_min = min(prices)
        y_max = max(prices)
        buffer = (y_max - y_min) * 0.1 or 1
        ax.set_ylim(y_min - buffer, y_max + buffer)

        ax.set_title("Live Toncoin Price (Ton/USD)", color='white')
        ax.set_xlabel("30-seconds interval", color='white')
        ax.set_ylabel("Price (USD)", color='white')
        plt.xticks(rotation=45, ha='right', color='white')
        ax.set_xticklabels([])
        ax.legend(loc="upper left")
        ax.grid(False)

        ax.tick_params(axis='x', which='both', bottom=False, top=False)
        ax.tick_params(axis='y', which='both', left=False, right=False)

        plt.figtext(0.95, 0.91, f"Current Price: ${price:,.2f}", horizontalalignment='right', fontsize=12, color='white', bbox=dict(facecolor=color_code, alpha=1, edgecolor='white', boxstyle='round,pad=0.5'))

        save_to_csv()

def update_plot(frame):
    asyncio.run(update_plot_async())

def show_ai_prediction(event):
    if len(prices) >= 150:  # Ensure sufficient data points
        try:
            # Convert deque to numpy array for ARIMA
            prices_array = np.array(prices, dtype=float)

            # Fit the ARIMA model
            model = ARIMA(prices_array, order=(5, 1, 0))  # (p=5, d=1, q=0) as an example
            fitted_model = model.fit()

            # Predict the next values
            future_steps = {'1 minute': 1, '3 minutes': 3, '5 minutes': 5}
            predictions = {}

            for label, step in future_steps.items():
                future_price = fitted_model.forecast(steps=step)[-1]  # Get the last forecasted value
                current_price = prices[-1]
                price_trend = "↑ High" if future_price > current_price else "↓ Low"
                predictions[label] = (future_price, price_trend)

            # Create a prediction message string
            prediction_message = "\n".join(
                [f"Predicted TON Price in {label}: ${predicted_price:,.2f} ({trend})"
                 for label, (predicted_price, trend) in predictions.items()]
            )

            # Show the prediction message in a pop-up
            messagebox.showinfo("AI Prediction", prediction_message)

        except Exception as e:
            messagebox.showerror("Prediction Error", f"Error occured during AI prediction: {e}")
    else:
        messagebox.showwarning("Insufficient Data", "Not enough data available for AI prediction.")

def predict_ton_price_5_years():
    try:
        # Load historical data
        historical-data = pd.read_csv(r"C:\Cryptocurrencies Simulation\historical-data\ton-usd-max.csv")
        historical-data['snapped_at'] = pd.to_datetime(historical-data['snapped_at'])
        historical-data = historical-data.sort_values(by='snapped_at')

        # Prepare data for regression
        historical-data['time_numeric'] = (historical-data['snapped_at'] - historical-data['snapped_at'].min()).dt.total_seconds()
        X = historical-data[['time_numeric']]
        y = historical-data['price']

        # Train linear regression model
        model = LinearRegression()
        model.fit(X, y)

        # Predict next 5 years
        seconds_in_5_years = 5 * 365 * 24 * 60 * 60
        future_times = pd.DataFrame({'time_numeric': X['time_numeric'].max() + np.arange(24 * 60 * 60, seconds_in_5_years + 1, 24 * 60 * 60)})
        future_prices = model.predict(future_times)

        # Generate future dates
        future_dates = historical-data['snapped_at'].max() + pd.to_timedelta(np.arange(1, len(future_prices) + 1), unit='D')

        # Combine historical and future data
        future_data = pd.DataFrame({'snapped_at': future_dates, 'price': future_prices})
        combined_data = pd.concat([historical-data[['snapped_at', 'price']], future_data], ignore_index=True)

        return combined_data

    except Exception as e:
        messagebox.showerror("Prediction Error", f"Error predicting future prices: {e}")
        return None


def display_historical-data(event):
    try:
        full_data = predict_ton_price_5_years()
        if full_data is None:
            return

        current_time = pd.Timestamp.now().tz_localize(full_data['snapped_at'].dt.tz)
        historical-data = full_data[full_data['snapped_at'] <= current_time]
        future_data = full_data[full_data['snapped_at'] > current_time]

        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(historical-data['snapped_at'], historical-data['price'], color=color_code, label="Historical Price")
        ax.plot(future_data['snapped_at'], future_data['price'], color='cyan', linestyle='dashed', label="Predicted Price")

        ax.set_title("TON Price History and 5-Year Predictions", fontsize=16)
        ax.set_xlabel("Time", fontsize=12)
        ax.set_ylabel("Price (USD)", fontsize=12)
        ax.tick_params(axis='x', rotation=45, labelsize=10)
        ax.grid(False)
        ax.legend()

        plt.show(block=False)

    except Exception as e:
        messagebox.showerror("Display Error", f"Error displaying historical data: {e}")

fig, ax = plt.subplots(figsize=(8, 4), dpi=80)

plt.subplots_adjust(left=0.1, right=0.9, top=0.85, bottom=0.2)

fig.canvas.manager.set_window_title('CryptoCompare - TON')
fig.canvas.manager.toolbar.setVisible(False)

ax_button = plt.axes([0.7, 0.07, 0.2, 0.075])
button = Button(ax_button, 'Show Prediction')
button.ax.set_facecolor(color_code)
button.color = color_code
button.hovercolor = color_code
button.on_clicked(show_ai_prediction)

ax_button_hist = plt.axes([0.10, 0.07, 0.2, 0.075])
button_hist = Button(ax_button_hist, 'Historical Data')
button_hist.ax.set_facecolor(color_code)
button_hist.color = color_code
button_hist.hovercolor = color_code
button_hist.on_clicked(display_historical-data)

line, = ax.plot([], [], color=color_code, label="TON/USD")

img = plt.imread(ton_logo_path)
imagebox = OffsetImage(img, zoom=0.4, alpha=0.3)
ab = AnnotationBbox(imagebox, (0.50, 0.50), xycoords='axes fraction', boxcoords="axes fraction", frameon=False)
ax.add_artist(ab)

ani = animation.FuncAnimation(fig, update_plot, interval=30000, cache_frame_data=False)

plt.show()