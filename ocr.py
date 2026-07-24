# ocr_loop.py
import os
from pathlib import Path

from PIL import Image, ImageChops
import pytesseract
import numpy as np
import shutil

# -------------------------------------------------
# 1️⃣ CONFIGURATION
# -------------------------------------------------
IMAGE_DIR = Path("/home/anna/Pictures/muosScreenshots/")
LOOKUP_TABLE_DIR = Path("lookup_table")

blacks_lookup = {}
for file in LOOKUP_TABLE_DIR.iterdir():
    character = os.path.basename(file)
    for sample in Path(file).iterdir():
        sample_blacks_value = int(os.path.basename(sample).replace(".png", ""))
        blacks_lookup[sample_blacks_value] = character


w = 22
start = 549
CROP_BOXES = [(start + w * i, 400, start + w * (i + 1), 440) for i in range(4)]


def get_png_files(folder: Path):
    """Return a list of absolute Path objects for all *.png files in *folder*."""
    return sorted(p for p in folder.iterdir() if p.suffix.lower() == ".png")


def countblack(img):
    arr = np.array(img)
    return int(np.sum(arr == 0))


def count_and_save(black_count, img):
    for char_folder in LOOKUP_TABLE_DIR.iterdir():
        for sample in Path(char_folder).iterdir():
            name = str(black_count) + ".png"
            if name in str(sample):
                return
    img.save("blacks/" + name)


def ocr_image(image_path: Path) -> str:
    """Open the image, crop to CROP_BOX, run Tesseract OCR, and return the cleaned text."""
    with Image.open(image_path) as img:
        img = img.convert("RGB")
        text = ""
        for idx, box in enumerate(CROP_BOXES):
            crop = img.crop(box)
            black_count = countblack(crop)
            count_and_save(black_count, crop)
            ImageChops.invert(crop).save(f"crop{idx + 1}.png")
            char = blacks_lookup.get(black_count, "")
            if char:
                text += char
        return text


def main():
    if not IMAGE_DIR.is_dir():
        raise FileNotFoundError(f"Folder not found: {IMAGE_DIR}")

    png_files = get_png_files(IMAGE_DIR)
    if not png_files:
        print("No PNG files found.")
        return

    for img_path in png_files:
        print(f"\nProcessing: {img_path.name}")
        try:
            detected = ocr_image(img_path)
            print(f'Detected text: "{detected}"')
            if detected.startswith("B"):
                shutil.copyfile(img_path, f"web/level_overview/{detected}.png")
                level_dir = Path("levels") / detected
                level_dir.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(img_path, level_dir / img_path.name)
                shutil.copyfile(img_path, f"out/{detected}_{img_path.name}")
                if "muOS" in str(img_path):
                    print(str(img_path).replace("muOS", detected))
        except Exception as e:
            print(f"Error processing {img_path.name}: {e}")

    for level in Path("levels").iterdir():
        for idx, screenshot in enumerate(Path(level).iterdir()):
            if "muOS" in str(screenshot):
                shutil.copyfile(screenshot, level / f"{idx}.png")


if __name__ == "__main__":
    main()
