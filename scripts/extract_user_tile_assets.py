from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "圖片素材"
ASSET_DIR = ROOT / "assets" / "tiles"
OUTPUT_SIZE = (160, 220)

# The provided JPG is arranged as dots, bamboo, dragons/winds, characters,
# then flowers. The bamboo and honor sections are not in simple left-to-right
# engine order, so keep the mapping explicit.
CROP_BOXES_BY_CODE = {
    "1p": (1, 0, 99, 129),
    "2p": (106, 0, 100, 129),
    "3p": (213, 0, 99, 129),
    "4p": (319, 0, 99, 137),
    "5p": (424, 0, 100, 129),
    "6p": (1, 138, 99, 130),
    "7p": (101, 138, 105, 130),
    "8p": (213, 138, 99, 130),
    "9p": (319, 138, 99, 130),
    "1s": (319, 439, 101, 137),
    "2s": (213, 295, 99, 130),
    "3s": (431, 295, 99, 130),
    "4s": (320, 295, 100, 130),
    "5s": (0, 446, 96, 125),
    "6s": (97, 444, 109, 129),
    "7s": (215, 446, 99, 130),
    "8s": (106, 295, 100, 130),
    "9s": (1, 295, 99, 130),
    "1z": (224, 608, 99, 130),
    "2z": (337, 608, 99, 130),
    "3z": (454, 608, 99, 130),
    "4z": (572, 608, 100, 130),
    "5z": (0, 609, 99, 130),
    "6z": (113, 607, 100, 130),
    "7z": (702, 608, 98, 130),
    "1m": (0, 752, 99, 130),
    "2m": (105, 752, 99, 130),
    "3m": (210, 752, 99, 130),
    "4m": (315, 752, 100, 130),
    "5m": (420, 752, 100, 130),
    "6m": (0, 891, 99, 130),
    "7m": (105, 891, 99, 130),
    "8m": (210, 891, 99, 130),
    "9m": (314, 893, 99, 130),
}


def find_source_image() -> Path:
    candidates = sorted(
        path
        for pattern in ("*.jpg", "*.jpeg", "*.png", "*.webp")
        for path in SOURCE_DIR.glob(pattern)
    )
    if not candidates:
        raise FileNotFoundError(f"No source image found in {SOURCE_DIR}")
    return candidates[0]


def normalize_tile(crop: Image.Image) -> Image.Image:
    tile = ImageOps.contain(crop.convert("RGB"), OUTPUT_SIZE)
    canvas = Image.new("RGB", OUTPUT_SIZE, "#f6f3ec")
    x = (OUTPUT_SIZE[0] - tile.width) // 2
    y = (OUTPUT_SIZE[1] - tile.height) // 2
    canvas.paste(tile, (x, y))
    return canvas


def main() -> None:
    source = find_source_image()
    image = Image.open(source).convert("RGB")
    ASSET_DIR.mkdir(parents=True, exist_ok=True)

    for code, (x, y, width, height) in CROP_BOXES_BY_CODE.items():
        crop = image.crop((x, y, x + width, y + height))
        normalize_tile(crop).save(ASSET_DIR / f"{code}.png")

    print(f"Extracted {len(CROP_BOXES_BY_CODE)} tile images from {source}")


if __name__ == "__main__":
    main()
