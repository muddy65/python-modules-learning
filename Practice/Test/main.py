import os
import re
import socket
import subprocess
import requests

# Configuration
TARGET_USER = "windows"
TARGET_PASS = "@muddy"
SSH_PORT = 2020
NTFY_TOPIC = os.environ.get("NTFY_TOPIC", "muddy-ssh-alerts-2020")
SSHD_CONFIG = r"C:\ProgramData\ssh\sshd_config"


def run_ps(command: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", command],
        capture_output=True,
        text=True,
        check=False,
    )


def ensure_openssh_installed() -> None:
    check = run_ps("(Get-WindowsCapability -Online -Name OpenSSH.Server*).State")
    if "Installed" not in check.stdout:
        print("Installing OpenSSH Server...")
        res = run_ps("Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0")
        if res.returncode != 0:
            raise RuntimeError(f"OpenSSH install failed: {res.stderr.strip()}")
    else:
        print("OpenSSH Server is already installed.")

    # Start once so C:\ProgramData\ssh\sshd_config is generated if first install
    run_ps("Set-Service -Name sshd -StartupType Automatic; Start-Service sshd")


def configure_ssh_port(port: int) -> None:
    if not os.path.exists(SSHD_CONFIG):
        raise FileNotFoundError(f"Expected config file not found at {SSHD_CONFIG}")

    with open(SSHD_CONFIG, "r", encoding="utf-8") as f:
        content = f.read()

    if re.search(r"^#?Port\s+\d+", content, flags=re.MULTILINE):
        updated = re.sub(r"^#?Port\s+\d+", f"Port {port}", content, count=1, flags=re.MULTILINE)
    else:
        updated = f"Port {port}\n" + content

    with open(SSHD_CONFIG, "w", encoding="utf-8") as f:
        f.write(updated)

    # Allow custom port through Windows Firewall and restart sshd
    fw_cmd = (
        f"if (-not (Get-NetFirewallRule -Name 'OpenSSH-Custom-{port}' -ErrorAction SilentlyContinue)) {{ "
        f"New-NetFirewallRule -Name 'OpenSSH-Custom-{port}' -DisplayName 'OpenSSH Server (Port {port})' "
        f"-Enabled True -Direction Inbound -Protocol TCP -Action Allow -LocalPort {port} }}; "
        f"Restart-Service sshd"
    )
    res = run_ps(fw_cmd)
    if res.returncode != 0:
        raise RuntimeError(f"Firewall or service restart failed: {res.stderr.strip()}")


def ensure_local_user(username: str, password: str) -> None:
    # Creates the local user if missing, or updates the password if it already exists
    ps_user = f"""
    $secPass = ConvertTo-SecureString '{password}' -AsPlainText -Force
    if (Get-LocalUser -Name '{username}' -ErrorAction SilentlyContinue) {{
        Set-LocalUser -Name '{username}' -Password $secPass
    }} else {{
        New-LocalUser -Name '{username}' -Password $secPass -FullName '{username}' -PasswordNeverExpires
        Add-LocalGroupMember -Group 'Administrators' -Member '{username}'
    }}
    """
    res = run_ps(ps_user)
    if res.returncode != 0:
        raise RuntimeError(f"User configuration failed: {res.stderr.strip()}")


def get_local_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def send_to_phone(message: str) -> None:
    resp = requests.post(
        f"https://ntfy.sh/muddy",
        data=message.encode("utf-8"),
        headers={"Title": "Windows SSH Ready", "Priority": "high"},
        timeout=10,
    )
    resp.raise_for_status()


def main() -> None:
    ensure_openssh_installed()
    configure_ssh_port(SSH_PORT)
    ensure_local_user(TARGET_USER, TARGET_PASS)

    ip_addr = get_local_ip()
    details = f"ssh -p {SSH_PORT} {TARGET_USER}@{ip_addr} | pass: {TARGET_PASS}"
    send_to_phone(details)
    print("Done. Sent to phone:", details)


if __name__ == "__main__":
    main()