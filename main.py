"""Publish the checked-in PNG byte for byte without a browser or network."""

from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile

ENTRY = Path(__file__).resolve().with_name("entry.png")


def write_entry(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    output = directory / ENTRY.name
    if output.resolve() != ENTRY:
        copyfile(ENTRY, output)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=Path("/output"))
    write_entry(parser.parse_args().directory)
