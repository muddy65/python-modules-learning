import os
import re
import subprocess

# Automatically points to C:\Users\<YourUsername>\WifiBackup
# Change to r"C:\WifiBackup" only if running VS Code as Administrator
save_dir = os.path.join(os.path.expanduser("~"), "WifiBackup")

# exist_ok=True prevents an error if the folder already exists
os.makedirs(save_dir, exist_ok=True)

users_file = os.path.join(save_dir, "wifi_users.txt")
pass_file = os.path.join(save_dir, "pass.txt")


def get_wifi_users():
    cmd = "netsh wlan show profiles"
    results = subprocess.run(
        ["powershell.exe", "-Command", cmd], capture_output=True, text=True
    )

    if results.stderr:
        print(f"Error occurred: {results.stderr}")
        return

    profiles = re.findall(r"All User Profile\s*:\s*(.+)", results.stdout)

    with open(users_file, "w", encoding="utf-8") as f:
        for profile in profiles:
            f.write(profile.strip() + "\n")


def get_all_user_passwords():
    with open(users_file, "r", encoding="utf-8") as f:
        users = [line.strip() for line in f if line.strip()]

    with open(pass_file, "w", encoding="utf-8") as out_file:
        for user in users:
            try:
                cmd = f'netsh wlan show profile name="{user}" key=clear'
                process = subprocess.run(
                    ["powershell.exe", "-Command", cmd],
                    capture_output=True,
                    text=True,
                )

                if process.stderr:
                    print(
                        f"Error occurred for {user}: {process.stderr.strip()}"
                    )
                else:
                    # Extract only the password after "Key Content :"
                    key_match = re.search(
                        r"Key Content\s*:\s*(.+)", process.stdout
                    )
                    password = (
                        key_match.group(1).strip()
                        if key_match
                        else "No password / Open network"
                    )

                    line = f"{user} : {password}"
                    print(line)  # Prints to your terminal
                    out_file.write(line + "\n")  # Saves to pass.txt

            except subprocess.SubprocessError as err:
                print(f"Fatal error in subprocess: {err}")


get_wifi_users()
get_all_user_passwords()

print(f"\nFiles saved successfully in directory: {save_dir}")
