# Project Documentation

Technical audit of the repository at `cryptocurrency-forecasting-and-prediction`. Every statement below is traced to a file and line in the committed source, unless it is explicitly listed under `Not Verifiable From the Codebase`.

The project is a Windows desktop Python application. It is not a web application, not a service, and not deployed anywhere.

## Project Purpose

The project retrieves live cryptocurrency prices from the CryptoCompare API, displays them on continuously updating matplotlib charts, and applies statistical forecasting to each coin. Seven cryptocurrencies are supported, each implemented as its own script: Binance Coin (BNB), Bitcoin (BTC), Dogecoin (DOGE), Ethereum (ETH), Solana (SOL), Toncoin (TON), and Tron (TRX). All values are priced in USD.

The repository contains 8 Python files totalling 1,961 lines: `main.py` (174 lines) plus seven coin scripts of 250 lines each for binance, bitcoin, dogecoin, ethereum, and solana, 262 lines for tron, and 275 lines for ton.

A companion academic paper, `research-paper-imrad.pdf`, is included. Its printed title is `CRYPTOCURRENCY PREDICTION: INTEGRATING AI WITH REAL TIME DATA`, and its printed author names, in order, are `Al Duane Mirasol`, `Jay Suizo`, `Jay Mariel Duhig`, and `Reche Mae Albofera`, with the affiliation line `Cebu Technological University of Ginatilan Extension Campus`. It is a 4-page document containing the sections INTRODUCTION, METHODS, RESULTS, and DISCUSSION, with no abstract, acknowledgements, or individual-contribution statement. The paper is a companion artifact only; it is not executed by the code and its figures are not project results.

## Main Features

| Feature | Implementation | Reference |
| --- | --- | --- |
| Live price polling | One HTTP GET per coin per tick, 30-second interval | `crypto-compare-bitcoin.py:21`, `:248` |
| Rolling window | `deque(maxlen=200)` for timestamps and prices | `crypto-compare-bitcoin.py:33-34` |
| Stationarity handling | ADF test, p-value threshold 0.05, first-order differencing when non-stationary | `crypto-compare-bitcoin.py:37-40`, `:94-97` |
| Continuous short forecast | ARIMA(5, 1, 0) refitted per tick with a silent 1-step forecast | `crypto-compare-bitcoin.py:100-104` |
| On-demand forecast | Show Prediction button, requires 150 samples, forecasts 1, 3, and 5 steps | `crypto-compare-bitcoin.py:137`, `:147-163`, `:227-232` |
| Long-horizon forecast | Historical Data button, 5-year linear regression projection | `crypto-compare-bitcoin.py:170-192`, `:234-239` |
| CSV persistence | One appended row per tick: timestamp, price, directional symbol | `crypto-compare-bitcoin.py:67-77` |
| Failure handling | Up to 5 retries, doubling backoff from 1 second, then an error dialog | `crypto-compare-bitcoin.py:55-65` |
| Presentation | Dark background, per-coin colour, faded logo, hidden toolbar | `crypto-compare-bitcoin.py:19`, `:24`, `:243-246`, `:225` |
| Process launcher | Console menu to run, close, restart, or exit | `main.py:58-66`, `:70-161` |

Two matplotlib buttons are present in every coin script: `Show Prediction` and `Historical Data`. Nine module-level functions exist in every coin script.

## Technologies and Frameworks

| Category | Technology | Role |
| --- | --- | --- |
| Language | Python | Application language |
| Asynchronous HTTP | aiohttp | Live price retrieval |
| Numerical computing | numpy | Array conversion, differencing, time-step generation |
| Dataframes | pandas | History CSV loading and time handling |
| Statistics | statsmodels | ADF test and ARIMA model |
| Machine learning | scikit-learn | Linear regression for the 5-year projection |
| Plotting | matplotlib | Charts, animation, buttons, logo overlay |
| GUI toolkit | tkinter | Modal message boxes |
| Process control | subprocess | Standard library, child process management |
| External service | CryptoCompare API | Sole data source |

`requirements.txt` declares exactly 8 packages, all unpinned: aiohttp, numpy, matplotlib, scikit-learn, tkinter, pandas, statsmodels, pmdarima. Checks for this audit were performed with Python 3.12.10.

Two declared items are unused. `pmdarima` is imported in all seven coin scripts but the `pm.` namespace is never called. `os` is imported in the coin scripts but never referenced. `tkinter` ships with the standard library and is listed as a dependency for convenience.

## System Architecture

The system has two tiers: a console launcher and seven independent coin processes.

`main.py` is a console menu that manages the seven coin scripts as child processes created with `subprocess.Popen`, held in a dictionary keyed by filename (`main.py:6-13`, `:68`). It offers seven menu actions: run one script, run all scripts, close one, close all, restart one, restart all, and exit (`main.py:70-161`). Shutdown calls `terminate()` and `wait()` on each process (`main.py:21-30`), and every child is stopped on `KeyboardInterrupt` before exit (`main.py:162-169`).

Each coin script is self-contained. There is no shared module, package, or common library; the seven scripts duplicate their logic rather than importing from each other. Each script runs its own event loop and its own matplotlib window.

Per-tick data flow, using `crypto-compare-bitcoin.py` as the reference implementation; the other six scripts match this structure:

| Stage | Detail | Reference |
| --- | --- | --- |
| Schedule | `FuncAnimation` drives the frame callback on a 30,000 ms interval | `:248` |
| Callback | Synchronous `update_plot` calls `asyncio.run(update_plot_async())` | `:133-134` |
| Fetch | `aiohttp` GET to the CryptoCompare price endpoint, JSON parsed, `data["USD"]` extracted | `:21`, `:42-53` |
| Retry | Up to 5 attempts with doubling backoff, then a Tkinter error dialog | `:55-65` |
| Buffer | Timestamp and price appended to bounded deques | `:33-34`, `:83-85` |
| Model | ADF test, optional differencing, ARIMA(5, 1, 0) fitted, 1-step forecast | `:88-104` |
| Plot | Line data, axes limits, title, price annotation refreshed | `:109-129` |
| Persist | One CSV row appended | `:67-77`, `:131` |

The seven scripts are fully independent. No script reads another script's data, and no comparison logic exists between coins.

## Frontend

The project contains no web frontend. There is no HTML, CSS, or JavaScript, no frontend framework, no component library, and no template or asset build.

What plays that role instead:

- A matplotlib window per coin, styled with `plt.style.use('dark_background')` (`crypto-compare-bitcoin.py:19`).
- A per-coin brand colour constant applied to the line, buttons, and price annotation (`:24`, `:129`, `:229-238`, `:241`).
- A faded coin logo composited into the axes with `OffsetImage` and `AnnotationBbox` (`:243-246`).
- The matplotlib toolbar hidden and the window titled `CryptoCompare - <SYMBOL>` (`:224-225`).
- Tkinter modal dialogs for information, warnings, and errors (`:163`, `:166`, `:168`).
- A hidden Tkinter root created only to host those message boxes (`:26-27`).
- A console menu in `main.py` as the launcher interface (`main.py:70-161`).

## Backend

The project contains no backend service. There is no web framework, no HTTP server, no REST or GraphQL endpoint of its own, no request routing, no controller or service layer, and no background job runner.

What plays that role instead:

- Nine module-level functions in each coin script carry all business logic: `check_stationarity`, `fetch_<coin>_price`, `fetch_with_retry`, `save_to_csv`, `update_plot_async`, `update_plot`, `show_ai_prediction`, `predict_<coin>_price_5_years`, and `display_historical-data`.
- `main.py` acts as a process supervisor for those functions rather than as a request handler.
- Error handling is local to each script, using Tkinter dialogs rather than HTTP status codes.

## Database

The project contains no database. There is no database engine, driver, ORM, schema definition, migration, or connection string anywhere in the repository.

What plays that role instead:

- A CSV file per coin, appended in text mode with UTF-8 encoding and no header row. Each tick writes one row of timestamp, price, and a directional symbol (`↑`, `↓`, or `→`) (`crypto-compare-bitcoin.py:67-77`).
- Output paths are per coin, for example `C:\Cryptocurrencies Simulation\datasets\bitcoin_prices.csv` (`:22`).
- Long-horizon forecasting reads a CryptoCompare history CSV with the columns `snapped_at` and `price` from `C:\Cryptocurrencies Simulation\historical-data\<coin>-usd-max.csv` (`:172`).

Storage is therefore append-only flat files. There are no indexes, no queries, no transactions, and no schema enforcement.

## APIs and Integrations

The project integrates with exactly one external service: the CryptoCompare price API.

| Property | Value |
| --- | --- |
| Endpoint | `https://min-api.cryptocompare.com/data/price?fsym=<SYMBOL>&tsyms=USD` |
| Method | HTTP GET |
| Call rate | Once per coin per 30-second tick |
| Authentication | None sent |
| Response handling | JSON parsed, `data["USD"]` extracted |
| Reference | `crypto-compare-bitcoin.py:21`, `:42-53` |

This is the only outbound network call in the codebase. There is no SDK, no other third-party service, no webhooks, and no outbound messaging. No API key, token, or credential appears anywhere in the repository, and the request carries no authorization header.

`crypto-compare-ton.py` is the only script that sets a request timeout of 10 seconds, checks for HTTP status 200, and handles `aiohttp.ClientError` and `asyncio.TimeoutError` separately (`:49`, `:50`, `:58`, `:61`).

## Authentication and Authorization

The project has no authentication and no authorization. There is no login, no user account, no role model, no permission check, no session or token handling, and no credential storage.

This is consistent with the architecture: each coin script is a local desktop process that opens its own window, and the only remote party is the CryptoCompare endpoint, which is called without credentials.

The repository contains no secrets, no `.env` file, and no environment variable reads. `os.environ` is never referenced.

## Real-Time Communication

The project implements no real-time push technology. There is no WebSocket, no Server-Sent Events connection, no long-polling channel, and no message broker.

What it uses instead is periodic pull:

- matplotlib `FuncAnimation` calls the frame callback on a 30,000 ms interval (`crypto-compare-bitcoin.py:248`).
- Each callback performs one outbound HTTP GET and parses the response (`:133-134`, `:42-53`).
- Data flows in one direction only, from CryptoCompare to the local window. Nothing is pushed to the client, and no inbound channel exists.

The axis label reads `30-seconds interval` (`:119`). The application is a live chart on a 30-second poll, not a streaming or tick-level feed.

## Docker and Deployment

The project contains no containerisation and no deployment configuration. There is no `Dockerfile`, no `docker-compose` file, no Kubernetes manifest, no infrastructure-as-code, no environment configuration template, and no release or deployment script. There is also no CI configuration and no `.github` directory.

The project runs as local Python processes on Windows and requires a desktop session, because it creates a matplotlib window and a Tk root. Packaging, distribution, and installation are limited to `pip install -r requirements.txt`.

`.gitignore` contains exactly three entries: `research-paper-imrad`, `historical-data`, and `datasets`. None of those three paths exist in the working tree.

## Testing

The project contains no automated tests. There are no test files, no test directory, no test framework in use, no fixtures, no mocks, no assertions outside dialog logic, no coverage configuration, and no CI job that would execute a test suite.

Verification is manual only: the console menu in `main.py` and the visual output of each matplotlib window. No test coverage can be reported because no test exists.

## Security

The project's security surface is small, and its main risks are operational rather than adversarial.

| Area | Finding |
| --- | --- |
| Authentication and authorization | None implemented; see the dedicated section above |
| Secrets in repository | None. No API key, token, or password is stored |
| Environment configuration | None. `os.environ` is never read |
| Inbound network listeners | None. The project opens no port and runs no server |
| Outbound network calls | One, to the CryptoCompare HTTPS endpoint |
| User input | Console menu choices only, validated with `isdigit()` and range checks (`main.py:89`, `:122`) |
| API response validation | Presence of the `USD` key is checked before use (`crypto-compare-bitcoin.py:47-50`) |
| Dependency pinning | None. All 8 requirements are unpinned, so builds are not reproducible |
| Logging framework | None. Diagnostics use `print` to the console |

The most consequential reliability issue is not security but portability: all data and image paths are hardcoded absolute Windows paths under `C:\Cryptocurrencies Simulation\`. No vulnerability scan, dependency audit, or penetration test has been performed on this repository.

## Technical Patterns and Design Decisions

| Pattern | Where | What the code does |
| --- | --- | --- |
| One script per asset | Seven `crypto-compare-*.py` files | Duplicated logic with per-coin constants instead of a shared module |
| Configuration by module constants | `api_url`, `csv_file_path`, logo path, `color_code` | Each script is specialised by editing its own constants |
| Script-per-window model | `plt.subplots` then `plt.show()` at module level | Blocking GUI loop per coin |
| Async wrapped in a sync callback | `asyncio.run(update_plot_async())` | A new event loop is created on every frame |
| Bounded in-memory buffer | `deque(maxlen=200)` | Caps retained samples per coin |
| Statistical gating before modelling | ADF test, p-value 0.05 | Differencing applied only when data is non-stationary |
| Two forecasting models | ARIMA(5, 1, 0) and `LinearRegression` | ARIMA for short horizons, regression for the 5-year projection |
| Continuous plus on-demand fitting | Silent 1-step forecast per tick, button-driven 1/3/5-step forecast | Cheap continuous signal plus an explicit user request |
| Sample-count guard rails | `len(prices) > 10` and `len(prices) >= 150` | Prevents model fitting on insufficient data |
| Layered resilience | `fetch_<coin>_price` wrapped by `fetch_with_retry` | Up to 5 attempts with doubling backoff before surfacing an error |
| Side effects at import time | CSV append and model fit inside the frame callback | Keeps persistence and training on the update path |
| Hidden GUI host | `root = Tk()` then `root.withdraw()` | Provides a parent for message boxes without a visible window |

One declared dependency is not part of the implemented design: `pmdarima` is imported in all seven coin scripts but the `pm.` namespace is never called.

## Practical Contributions

The repository evidences a completed academic project, but it does not support attributing work to individuals.

What can be stated from the repository:

- Git history contains a single commit, `5523569`, with message `TechXPO - December 04, 2024`, authored by `alduanemirasol <alduanecuevasmirasol@gmail.com>` on Mon Feb 2 22:12:05 2026 +0800. There are no other commits and no branches to compare.
- The project produced a 4-page IMRaD paper naming four printed authors, which shows a complete academic deliverable covering introduction, methods, results, and discussion.
- The codebase implements a full vertical slice: external data retrieval, persistence, statistical modelling, two forecasting horizons, a desktop interface, error handling, and a process launcher.
- The paper's stated parameters match the code for the 30-second retrieval interval, the 200 retained entries, the ARIMA order (5, 1, 0), the 1, 3, and 5 step forecast horizons, the 5-year regression horizon, the seven cryptocurrencies priced in USD, and CryptoCompare as the data source.

Who wrote which module cannot be determined from this repository, and no claim of individual authorship should be made.

## Resume-Relevant Facts

- Developed a Windows desktop Python application for live cryptocurrency price tracking and forecasting.
- Implemented live USD price retrieval for seven cryptocurrencies from the CryptoCompare API.
- Polled the price endpoint on a 30-second interval per cryptocurrency.
- Combined aiohttp asynchronous HTTP with matplotlib animation for continuous chart updates.
- Implemented an Augmented Dickey-Fuller stationarity test with automatic first-order differencing.
- Fitted ARIMA(5, 1, 0) models with statsmodels for short-horizon price forecasting.
- Produced on-demand 1, 3, and 5 step forecasts displayed against the current price.
- Built a five-year price projection with scikit-learn linear regression on historical price data.
- Logged every price observation to CSV with timestamp, price, and directional indicator.
- Added retry logic with five attempts and exponential backoff plus Tkinter error dialogs.
- Built a console launcher that starts, stops, and restarts coin scripts as separate processes.
- Applied a dark-themed matplotlib interface with per-coin brand colours and logo overlays.
- Documented the project in a 4-page IMRaD-format academic paper.
- Maintained a codebase of 8 Python files and 1,961 lines.

## Known Defects and Limitations

1. All seven coin scripts fail to compile. `python -m py_compile` reports `SyntaxError: cannot assign to expression here` at the line `historical-data = pd.read_csv(...)`. The name `historical-data` contains a hyphen and is not a valid Python identifier. Reported at line 172 in `crypto-compare-bitcoin.py`, `crypto-compare-binance.py`, `crypto-compare-dogecoin.py`, `crypto-compare-ethereum.py`, and `crypto-compare-solana.py`, at line 173 in `crypto-compare-tron.py`, and at line 187 in `crypto-compare-ton.py`. `main.py` compiles cleanly. Consequence: the coin scripts cannot run as committed.

2. The launcher cannot start any script. `main.py:58-66` lists `CryptoCompare_Bitcoin.py`, `CryptoCompare_Binance.py`, `CryptoCompare_Solana.py`, `CryptoCompare_Dogecoin.py`, `CryptoCompare_Ethereum.py`, `CryptoCompare_Ton.py`, and `CryptoCompare_Tron.py`, but the files on disk are named `crypto-compare-bitcoin.py` and so on. The names differ in both case and separator.

3. All paths are hardcoded and unavailable. Data and image paths are absolute Windows paths under `C:\Cryptocurrencies Simulation\`, for example `crypto-compare-bitcoin.py:22` and `:23`. The `datasets/` and `historical-data/` directories are gitignored and absent from the working tree, so CSV writes fail and history files cannot be read unless those folders are created at that exact path.

4. The paper describes a cross-cryptocurrency analysis step that has no counterpart in code. The seven scripts are fully independent, share no module, and contain no comparison logic, so no such analysis can be produced by this codebase.

5. Copy-paste artifacts appear across the parallel scripts. Five scripts define the function `predict_bnb_price_5_years` regardless of their own coin: `crypto-compare-bitcoin.py:170`, `crypto-compare-binance.py:170`, `crypto-compare-dogecoin.py:170`, `crypto-compare-ethereum.py:170`, and `crypto-compare-solana.py:170`. Exactly one script displays another coin's symbol in its dialog text: `crypto-compare-binance.py:158` reads `Predicted BTC Price` although its coin is Binance Coin.

6. The launcher's "restart all" option restarts nothing. In `main.py:48-51` the loop first stops each running process, then line 50 calls `processes.clear()` and line 51 iterates `processes.keys()`, which is now empty. No script is ever restarted, yet line 55 prints "All cryptocurrency scripts have been restarted."

Further limitations of a design rather than a fault:

- `crypto-compare-ton.py:70` sets `backoff = 2` while the other six scripts set `backoff = 1` at line 57, so only the Toncoin script starts its retry delay at 2 seconds.
- The 1, 3, and 5 step forecasts are labelled in minutes in the dialog (`crypto-compare-bitcoin.py:147`) while the sampling interval is 30 seconds (`:248`), so the labels and the step counts do not describe the same span of time.
- A new asyncio event loop is created on every animation frame (`:133-134`).
- Dependencies are unpinned, so the environment is not reproducible.
- `images/usdt_logo.png` is present but no script references it.
- `pmdarima` and `os` are imported and never used.

## Not Verifiable From the Codebase

The following items cannot be established from the source and must not be asserted in any derived document.

- Individual authorship of specific modules: unverifiable because git history holds a single commit, so no per-file or per-author history exists to attribute code.
- Any accuracy, RMSE, MAE, R-squared, or MAPE figure: unverifiable because the repository contains no evaluation code, no metric computation, and no test.
- Dataset sizes and row counts: unverifiable because the `datasets/` and `historical-data/` directories are gitignored and absent, so no stored data is available to count.
- Number of end users: unverifiable because the project has no telemetry, no accounts, no usage logging, and no distribution record.
- Deployment history: unverifiable because there is no Dockerfile, deployment script, environment configuration, or release record.
- CI status: unverifiable because no CI configuration and no workflow directory exists, so no pipeline result can be reported.
- Intended runtime environment: unverifiable because no documentation states supported platforms or interpreter versions beyond the local check on Python 3.12.10; the hardcoded Windows paths imply but do not prove Windows-only use.
- Market results or profitability: unverifiable because the code produces forecasts only, with no trading, order, or portfolio logic anywhere in the repository.

One additional caution applies to the companion paper. Its Bitcoin table ends in `.62/.58/.21`, while its prose and bar chart show `.63/.59/.22`, and its prose also cites `$96,834.66`, which matches neither. The paper states no accuracy metric, no train or test split, no sample size, and no backtest window. Its numbers are therefore internal claims and must not be reused as project results.
