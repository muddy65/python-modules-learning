import subprocess
import os

# Display computer configuration
# Display network connections
# Capture command output
# Check whether commands succeeded
# Handle errors

try:
    while True:
        cmd = input("Enter command (type 'quit' to exit): ")

        if cmd.lower() == "quit":
            print("Exiting program...")
            break

        try:
            process = subprocess.Popen(
                ["powershell.exe", "-Command", cmd],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            output, errors = process.communicate()

            
            if output:
                with open("C:/pythonLearning/subprocess/output.txt", "a") as f:
                    f.write(output)

            if errors:
                print(f"An error occurred: {errors}")

            if process.returncode == 0:
                print("Command executed successfully.")
            else:
                print(f"Command failed with return code: {process.returncode}")

        except OSError as e:
            print(f"Execution error: {e}")

except KeyboardInterrupt:
    print("\nProgram interrupted.")