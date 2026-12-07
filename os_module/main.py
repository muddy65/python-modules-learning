import os
for root, dir, files in os.walk("C:/Users/muiru"):
    for file in files:
        if file.endswith(".png"):
            absolute_path = os.path.abspath("file")
            with open("C:/PythonLearning/os_module/png_files", "a") as f:
                f.write(f"\n{file}, Location: {absolute_path}")
