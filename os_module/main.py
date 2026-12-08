import os

path = input("Enter directory to scan: ")

file_count = 0
directory_count = 0
total_size = 0

if os.path.exists(path) and os.path.isdir(path):

    for root, dirs, files in os.walk(path):

        directory_count += len(dirs)

        for file in files:

            file_count += 1

            full_path = os.path.join(root, file)

            total_size += os.path.getsize(full_path)

            if file.endswith(".py"):
                print(f"Python file: {full_path}")

            elif file.endswith(".txt"):
                print(f"Text file: {full_path}")

    print("\n--- SCAN RESULTS ---")
    print(f"Total files: {file_count}")
    print(f"Total directories: {directory_count}")
    print(f"Total size: {total_size} bytes")

else:
    print("Invalid directory!")