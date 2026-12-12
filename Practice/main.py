import re
from pathlib import Path


def find_name():
    # Locate output.txt relative to this script, so the working directory
    # you launch Python from does not affect the paths.
    project_dir = Path(__file__).resolve().parent.parent
    source_path = project_dir / "subprocess" / "output.txt"
    names_path = Path(__file__).resolve().parent / "names"

    profile_pattern = re.compile(r"All User Profile\s*:\s*(.+?)\s*$")

    with source_path.open("r", encoding="utf-8", errors="replace") as source, \
            names_path.open("a", encoding="utf-8") as names_file:
        for line in source:
            match = profile_pattern.search(line)
            if match:
                names_file.write(match.group(1) + "\n")


if __name__ == "__main__":
    find_name()
