"""Connect from this Windows laptop to an SSH server."""

import ctypes
import os
import shutil
import subprocess
import sys
from pathlib import Path


OPENSSH_CLIENT_CAPABILITY = "OpenSSH.Client~~~~0.0.1.0"


def find_ssh():
    """Find the Windows OpenSSH client executable, if it is installed."""
    ssh_on_path = shutil.which("ssh")
    if ssh_on_path:
        return ssh_on_path

    windows_dir = Path(os.environ.get("WINDIR", r"C:\Windows"))
    ssh_exe = windows_dir / "System32" / "OpenSSH" / "ssh.exe"
    return str(ssh_exe) if ssh_exe.is_file() else None


def install_ssh_client():
    """Install Windows' built-in OpenSSH client when it is missing."""
    if sys.platform != "win32":
        print("This installer currently supports Windows only.")
        return None

    if not ctypes.windll.shell32.IsUserAnAdmin():
        print("OpenSSH Client is missing. Run this program from an Administrator terminal to install it.")
        return None

    command = (
        "$ErrorActionPreference = 'Stop'; "
        f"Add-WindowsCapability -Online -Name '{OPENSSH_CLIENT_CAPABILITY}' | Out-Null"
    )
    try:
        subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", command],
            check=True,
        )
    except (FileNotFoundError, subprocess.CalledProcessError) as error:
        print(f"Could not install OpenSSH Client: {error}")
        return None

    return find_ssh()


def main():
    ssh_exe = find_ssh()
    if ssh_exe is None:
        ssh_exe = install_ssh_client()
        if ssh_exe is None:
            return 1

    host = input("Windows laptop address (IP or host name): ").strip()
    username = input("Windows username: ").strip()
    port_text = input("SSH port [22]: ").strip() or "22"

    if not host or host.startswith("-") or any(char.isspace() for char in host):
        print("Enter a valid IP address or host name.")
        return 1
    if not username or any(char.isspace() for char in username):
        print("Enter a valid Windows username (for a domain account, use DOMAIN\\username).")
        return 1

    try:
        port = int(port_text)
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        print("Port must be a number from 1 to 65535.")
        return 1

    print(f"Connecting to {username}@{host} on port {port}...")
    print("SSH will ask for a password if password authentication is enabled; otherwise use your SSH key.")
    result = subprocess.run([ssh_exe, "-p", str(port), "-l", username, host])
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
