import subprocess

while True:
    cmd = input("Enter command to execute> ")

    results = subprocess.Popen(cmd, shell=True, capture_output=True, text=True)
    print(results.stdout)

    if cmd == "exit" :
        results.terminate()

    