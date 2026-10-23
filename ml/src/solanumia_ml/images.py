from pathlib import Path


def verify_image_readable(path: Path) -> None:
    """Validate decodeability with Pillow, without transforming the image."""
    from PIL import Image

    with Image.open(path) as image:
        image.verify()
