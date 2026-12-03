"""Write the pre-rendered edition into the make.fun runner's output directory."""

from pathlib import Path
from shutil import copyfile


def write_entry(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    copyfile(Path(__file__).with_name("entry.png"), directory / "entry.png")


if __name__ == "__main__":
    write_entry(Path("/output"))
