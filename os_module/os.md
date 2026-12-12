# OS MODULE
## `import os` this imports  the 'os' module that helps us intteract with the operating system files

## Commands
`os.getcwd()` .. Returns the current working directory we are in
`os.chdir(<file_Path>)` -- changes the directory to the specified one
`os.listdir()` -- Lists all the components in a folder
`os.makedirs(<filename>)` -- creates nested directories
`os.mkdir(<filename>)` -- creates a directory
`os.rmdir(<directoryname>)` -- deletes empty directory
`os.remove(<filename>)` -- deletes a file
`os.rename('file1', 'file2')` -- renames file1 to file2
`os.stat('filename')` -- prints information about a file
`st.mtime()` -- prints the modifying time
`os.walk()` scans all directories in a specified path and returns the root_file_path, directory, and files
`os.environ.get(<filename>)` -- print all environment variables
