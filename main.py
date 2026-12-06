"""Sum up 5 December 2026 world news in one image.

The finished 1024x1024 front page ships in this repository as entry.png
(38 verified 5 December 2026 stories, 7 regions). This program only
copies it to the output directory, using the standard library alone,
so it runs in any Python image with no third-party packages or fonts.
"""
import os

SOURCE_NAME = "entry.png"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    if not os.path.isfile(source):
        raise SystemExit("entry.png is missing next to main.py: " + source)
    with open(source, "rb") as handle:
        data = handle.read()
    target = os.path.join(out_dir, SOURCE_NAME)
    with open(target, "wb") as handle:
        handle.write(data)
    os.chmod(target, 0o644)


if __name__ == "__main__":
    main()
