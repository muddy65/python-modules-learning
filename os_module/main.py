import os

#os.makedirs("Python_Practice/OS_Module/File_Management")
path = "Python_Practice/OS_Module/File_Management"
if os.path.exists(path):

    os.rmdir(path)
    print("The folder exists and has been deleted")