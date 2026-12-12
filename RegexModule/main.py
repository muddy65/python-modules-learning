import re

text = "My name is Robert and I study computer science."

def search_name(text):
    results = re.search("Robert", text)
    if results:
        print("name found")
    else:
        print("Name not found")

def search_word(text):
    results = re.search("computer", text)
    if results:
        print("Word found")
    else:
        print("None")

search_name(text)
search_word(text)