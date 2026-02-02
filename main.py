import subprocess
import os
import signal
import time

def run_file(file_name):
    try:
        # Run the script in the background and store the process object
        process = subprocess.Popen(["python", file_name])
        return process
    except FileNotFoundError:
        print(f"Error: File '{file_name}' not found.")
        return None
    except PermissionError:
        print(f"Error: Permission denied to run '{file_name}'.")
        return None
    except Exception as e:
        print(f"An unexpected error occurred while running '{file_name}': {e}")
        return None

def stop_process(process):
    try:
        # Terminate the process
        process.terminate()
        process.wait()  # Wait for process termination
        print(f"Process {process.pid} terminated successfully.")
    except subprocess.SubprocessError as e:
        print(f"Error stopping process {process.pid}: {e}")
    except Exception as e:
        print(f"An unexpected error occurred while stopping process {process.pid}: {e}")

def restart_process(script, processes):
    # First stop the script, then run it again
    if script in processes:
        stop_process(processes[script])
        del processes[script]
    print(f"Restarting {script}...")
    process = run_file(script)
    if process:
        processes[script] = process
        print(f"{script} has been restarted.\n")
    else:
        print(f"Failed to restart {script}.\n")

def restart_all_processes(processes):
    # Stop all scripts and then restart them
    print("Restarting all cryptocurrency scripts...")
    for script, process in list(processes.items()):
        stop_process(process)
    processes.clear()  # Clear the dictionary before restarting
    for file in processes.keys():
        process = run_file(file)
        if process:
            processes[file] = process
    print("All cryptocurrency scripts have been restarted.\n")

def main():
    python_files = [
        "CryptoCompare_Bitcoin.py",
        "CryptoCompare_Binance.py",
        "CryptoCompare_Solana.py",
        "CryptoCompare_Dogecoin.py",
        "CryptoCompare_Ethereum.py",
        "CryptoCompare_Ton.py",
        "CryptoCompare_Tron.py"
    ]
    
    processes = {}  # Dictionary to store running processes

    while True:
        print("Choose an action:")
        print("1. Run a specific cryptocurrency script")
        print("2. Run all cryptocurrency scripts")
        print("3. Close a specific cryptocurrency script")
        print("4. Close all cryptocurrency scripts")
        print("5. Restart a specific cryptocurrency script")
        print("6. Restart all cryptocurrency scripts")
        print("7. Exit")

        try:
            choice = input("Enter your choice (1, 2, 3, 4, 5, 6, or 7): ").strip()

            if choice == "1":
                print("\nAvailable scripts:", end="")
                for idx, file in enumerate(python_files, start=1):
                    print(f"\n{idx}. {file}", end="", flush=True)
                
                file_choice = input("\nEnter the number of the script you want to run: ").strip()
                if file_choice.isdigit() and 1 <= int(file_choice) <= len(python_files):
                    script = python_files[int(file_choice) - 1]
                    if script in processes:  # Check if already running
                        print(f"{script} is already running.")
                    else:
                        print(f"Running {script}... Please wait.", end="", flush=True)
                        process = run_file(script)
                        if process:
                            processes[script] = process
                            print(".", end="", flush=True)  # Show loading dot with flush
                            time.sleep(0.5)  # Brief delay to simulate loading
                            print(f"\n{script} is now running in the background.\n")
                else:
                    print("Invalid choice. Please enter a valid script number.")

            elif choice == "2":
                print("Initializing cryptocurrency scripts. Please wait", end="")
                for file in python_files:
                    if file not in processes:  # Check if already running
                        process = run_file(file)
                        if process:
                            processes[file] = process
                    print(".", end="", flush=True)  # Show loading dots with flush for immediate display
                    time.sleep(0.5)  # Delay for a brief moment to simulate loading
                print("\nAll cryptocurrency scripts are now running in the background.\n")

            elif choice == "3":
                if processes:
                    print("\nAvailable scripts running:")
                    for idx, (file, process) in enumerate(processes.items(), start=1):
                        print(f"{idx}. {file} (PID: {process.pid})")

                    file_choice = input("Enter the number of the script you want to stop: ").strip()
                    if file_choice.isdigit() and 1 <= int(file_choice) <= len(processes):
                        script = list(processes.keys())[int(file_choice) - 1]
                        stop_process(processes[script])
                        del processes[script]
                    else:
                        print("Invalid choice. Please enter a valid script number.\n")
                else:
                    print("No scripts are currently running.\n")
            elif choice == "4":
                if processes:
                    for script, process in list(processes.items()):
                        stop_process(process)
                    processes.clear()
                    print("All cryptocurrency scripts have been stopped.\n")
                else:
                    print("No scripts are currently running.\n")
            elif choice == "5":
                if processes:
                    print("\nAvailable scripts running:")
                    for idx, (file, process) in enumerate(processes.items(), start=1):
                        print(f"{idx}. {file} (PID: {process.pid})")

                    file_choice = input("Enter the number of the script you want to restart: ").strip()
                    if file_choice.isdigit() and 1 <= int(file_choice) <= len(processes):
                        script = list(processes.keys())[int(file_choice) - 1]
                        restart_process(script, processes)
                    else:
                        print("Invalid choice. Please enter a valid script number.")
                else:
                    print("No scripts are currently running.\n")
            elif choice == "6":
                if processes:
                    restart_all_processes(processes)
                else:
                    print("No scripts are currently running to restart.\n")
            elif choice == "7":
                print("Thank you for using the program. Have a great day!")
                break
            else:
                print("Invalid choice. Please enter 1, 2, 3, 4, 5, 6, or 7.\n")
        except KeyboardInterrupt:
            print("\nProcess interrupted by user.")
            if processes:  # Stop all processes before exiting
                print("Stopping all running scripts...")
                for process in processes.values():
                    stop_process(process)
                processes.clear()
            break
        except Exception as e:
            print(f"An error occurred: {e}\n")

if __name__ == "__main__":
    main()