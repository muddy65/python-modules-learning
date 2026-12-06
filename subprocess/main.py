import os
import re
import subprocess


def run_powershell(command: str) -> str:
    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return result.stdout or result.stderr


def get_wifi_profiles() -> list[str]:
    raw = run_powershell("netsh wlan show profiles")
    profiles: list[str] = []

    for line in raw.splitlines():
        # Matches lines like: "    All User Profile     : MyHomeWiFi"
        match = re.search(r"All User Profile\s*:\s*(.+)$", line.strip())
        if match:
            ssid = match.group(1).strip()
            if ssid and ssid not in profiles:
                profiles.append(ssid)

    return profiles


def save_wifi_details(out_file: str = r"C:\pythonLearning\subprocess\password.txt") -> None:
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    profiles = get_wifi_profiles()

    with open(out_file, "a", encoding="utf-8") as f:
        for ssid in profiles:
            # Escape double quotes inside SSID if present
            safe_ssid = ssid.replace('"', '`"')
            details = run_powershell(f'netsh wlan show profile name="{safe_ssid}" key=clear')
            f.write(f"=== Profile: {ssid} ===\n")
            f.write(details.strip() + "\n\n")


if __name__ == "__main__":
    save_wifi_details()