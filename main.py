import os
import shutil
import sys


def main():
    source = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    with open(source, "rb") as image:
        if image.read(8) != b"\x89PNG\r\n\x1a\n":
            sys.exit("entry.png does not have a valid PNG signature")

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    destination = os.path.join(output_dir, "entry.png")
    os.makedirs(output_dir, exist_ok=True)
    shutil.copyfile(source, destination)
    print(f"entry.png: {os.path.getsize(destination)} bytes")


if __name__ == "__main__":
    main()
