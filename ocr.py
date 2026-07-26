# ocr_loop.py
import hashlib
import os
import shutil
from pathlib import Path

from PIL import Image, ImageChops
import pytesseract
import numpy as np

# -------------------------------------------------
# 1️⃣ CONFIGURATION
# -------------------------------------------------
IMAGE_DIR = Path("/home/anna/Desktop/muosScreenshots/")
LOOKUP_TABLE_DIR = Path("lookup_table")
MANUAL_MATCHES_DIR = Path("manual_matches")
WEB_LEVELS_DIR = Path("web/levels")
WEB_LEVEL_OVERVIEW_DIR = Path("web/level_overview")
WEB_UNMATCHED_DIR = Path("unmatched")
WEB_DIALOGUE_DIR = Path("web/levels/dialogue")

DIALOGUE_BOX = (15, 323, 20, 329)
DIALOGUE_COLOR = (128, 128, 128)

blacks_lookup = {}
for file in LOOKUP_TABLE_DIR.iterdir():
    character = os.path.basename(file)
    for sample in Path(file).iterdir():
        sample_blacks_value = int(os.path.basename(sample).replace(".png", ""))
        blacks_lookup[sample_blacks_value] = character


w = 22
start = 549
CROP_BOXES = [(start + w * i, 400, start + w * (i + 1), 440) for i in range(4)]


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def is_dialogue(image_path: Path) -> bool:
    with Image.open(image_path) as img:
        img = img.convert("RGB")
        crop = img.crop(DIALOGUE_BOX)
        arr = np.array(crop)
        target = np.array(DIALOGUE_COLOR)
        print(" check is dialoge")
        print(arr)
        print(bool(np.all(arr == target)))
        return bool(np.all(arr == target))


def build_manual_hash_set() -> set[str]:
    hashes = set()
    if not MANUAL_MATCHES_DIR.is_dir():
        return hashes
    for level_dir in MANUAL_MATCHES_DIR.iterdir():
        if not level_dir.is_dir():
            continue
        for img in level_dir.iterdir():
            if img.is_file() and img.suffix.lower() == ".png":
                hashes.add(file_hash(img))
    return hashes


def copy_manual_matches():
    if not MANUAL_MATCHES_DIR.is_dir():
        return
    for level_dir in sorted(MANUAL_MATCHES_DIR.iterdir()):
        if not level_dir.is_dir():
            continue
        level_name = level_dir.name
        dest = WEB_LEVELS_DIR / level_name
        dest.mkdir(parents=True, exist_ok=True)
        for img in level_dir.iterdir():
            if img.is_file() and img.suffix.lower() == ".png":
                shutil.copyfile(img, dest / img.name)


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

    for level_dir in WEB_LEVELS_DIR.iterdir():
        if level_dir.is_dir():
            for f in level_dir.iterdir():
                if f.is_file() and f.suffix.lower() == ".png":
                    f.unlink()
    if WEB_UNMATCHED_DIR.is_dir():
        for f in WEB_UNMATCHED_DIR.iterdir():
            if f.is_file():
                f.unlink()
    WEB_LEVEL_OVERVIEW_DIR.mkdir(parents=True, exist_ok=True)
    WEB_UNMATCHED_DIR.mkdir(parents=True, exist_ok=True)

    manual_hashes = build_manual_hash_set()
    print(f"Manual matches: {len(manual_hashes)} unique hashes")
    copy_manual_matches()

    png_files = get_png_files(IMAGE_DIR)
    if not png_files:
        print("No PNG files found.")
    else:
        for img_path in png_files:
            print(f"\nProcessing: {img_path.name}")
            try:
                if file_hash(img_path) in manual_hashes:
                    print("Skipped (exists in manual_matches)")
                    continue
                detected = ocr_image(img_path)
                print(f'Detected text: "{detected}"')
                if detected.startswith("B"):
                    level_dir = WEB_LEVELS_DIR / detected
                    level_dir.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(img_path, level_dir / img_path.name)
                    shutil.copyfile(img_path, f"out/{detected}_{img_path.name}")
                    if "muOS" in str(img_path):
                        print(str(img_path).replace("muOS", detected))
                else:
                    if is_dialogue(img_path):
                        WEB_DIALOGUE_DIR.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(img_path, WEB_DIALOGUE_DIR / img_path.name)
                    else:
                        shutil.copyfile(img_path, WEB_UNMATCHED_DIR / img_path.name)
            except Exception as e:
                print(f"Error processing {img_path.name}: {e}")

    for level in WEB_LEVELS_DIR.iterdir():
        screenshots = sorted(
            p for p in level.iterdir()
            if p.is_file() and p.suffix.lower() == ".png"
        )
        for idx, screenshot in enumerate(screenshots):
            shutil.copyfile(screenshot, level / f"{idx}.png")


if __name__ == "__main__":
    main()
