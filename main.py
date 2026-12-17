"""Brewed to Perfection: a sleepy owl barista's first latte art.

Writes the shipped 1024x1024 artwork to /output/entry.png.
One eye half-shut, feathers ruffled, heart hilariously crooked.
"""
import os
import shutil
import struct


def image_size(path: str) -> tuple[int, int]:
    """Read (width, height) from a PNG IHDR or JPEG SOF segment.

    The shipped artwork is a 1024x1024 JPEG stored as entry.png, so accept
    either container and verify the real dimensions instead of the suffix.
    """
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":  # JPEG: walk markers to a Start-Of-Frame
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                break
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry dimensions
                height, width = struct.unpack(">HH", data[i + 5:i + 9])
                return width, height
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    raise ValueError(f"{path} is not a valid PNG or JPEG")


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.exists(src):
        src = os.path.join(os.getcwd(), "entry.png")
    width, height = image_size(src)
    if (width, height) != (1024, 1024):
        raise ValueError(f"expected 1024x1024 artwork, got {width}x{height}")
    os.makedirs("/output", exist_ok=True)
    dst = "/output/entry.png"
    shutil.copyfile(src, dst)
    if image_size(dst) != (1024, 1024):
        raise ValueError("copied artwork failed image validation")
    print(f"wrote {dst} ({os.path.getsize(dst)} bytes, {width}x{height})")


if __name__ == "__main__":
    main()
