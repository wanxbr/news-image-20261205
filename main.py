"""Publish the pre-rendered edition in the make.fun sandbox."""

from pathlib import Path
from shutil import copyfile


def main():
    edition = Path(__file__).resolve().parent / "assets" / "entry.png"
    output = Path("/output") / "entry.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    copyfile(edition, output)


if __name__ == "__main__":
    main()
