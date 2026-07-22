# ocr_loop.py
import os
from pathlib import Path

from PIL import Image, ImageChops  # Pillow
import pytesseract
import numpy as np
import shutil

# -------------------------------------------------
# 1️⃣ CONFIGURATION
# -------------------------------------------------
# Folder that contains the PNG files
IMAGE_DIR = Path("/home/anna/Desktop/muosScreenshots/")
LOOKUP_TABLE_DIR = Path("web/lookup_table")

blacks_lookup = {}
for file in LOOKUP_TABLE_DIR.iterdir():
    character = os.path.basename(file)
    for sample in Path(file).iterdir():
        sample_file = os.path.basename(sample).replace(".png", "")
        sample_blacks_value = int(os.path.basename(sample).replace(".png", ""))
        blacks_lookup[sample_blacks_value] = character



# Rectangle to analyse: (left, upper, right, lower) – pixel coordinates
# Adjust these values to the area you care about in every picture.
w=22
start=549
CROP_BOX_1 = (start+w*0, 400, start+w*1, 440)   # x1,x2,y1,y2
CROP_BOX_2 = (start+w*1, 400, start+w*2, 440)   # x1,x2,y1,y2
CROP_BOX_3 = (start+w*2, 400, start+w*3, 440)   # x1,x2,y1,y2
CROP_BOX_4 = (start+w*3, 400, start+w*4, 440)   # x1,x2,y1,y2
# -------------------------------------------------

def get_png_files(folder: Path):
    """Return a list of absolute Path objects for all *.png files in *folder*."""
    return sorted(p for p in folder.iterdir() if p.suffix.lower() == ".png")


def countblack(img):
    arr = np.array(img)
    black_count = int(np.sum(arr == 0))
    return black_count

i=0000000
def count_and_save(img):
    global i
    black_count = countblack(img)
    i+=1
    # check if blacks count file already exists in loopkup folder
    for char_folder in LOOKUP_TABLE_DIR.iterdir():
        for sample in Path(char_folder).iterdir():
            name = str(black_count)+".png"
            if name in str(sample):
                return
    img.save("blacks/"+name)
    #img.save("blacks/"+str(black_count)+"____"+str(i)+".png")

def ocr_image(image_path: Path) -> str:
    """Open the image, crop to CROP_BOX, run Tesseract OCR, and return the cleaned text."""
    with Image.open(image_path) as img:
        # Ensure we are working with RGB (some PNGs are paletted)
        img = img.convert("RGB")
        crop1 = img.crop(CROP_BOX_1)
        crop2 = img.crop(CROP_BOX_2)
        crop3 = img.crop(CROP_BOX_3)
        crop4 = img.crop(CROP_BOX_4)
        count_and_save(crop1)
        count_and_save(crop2)
        count_and_save(crop3)
        count_and_save(crop4)

        ImageChops.invert(crop1).save("crop1.png")
        ImageChops.invert(crop2).save("crop2.png")
        ImageChops.invert(crop3).save("crop3.png")
        ImageChops.invert(crop4).save("crop4.png")

        c1 = blacks_lookup[countblack(crop1)]
        c2 = blacks_lookup[countblack(crop2)]
        c3 = blacks_lookup[countblack(crop3)]
        c4 = blacks_lookup[countblack(crop4)]

        text = ""
        if c1: text += c1
        if c2: text += c2
        if c3: text += c3
        if c4: text += c4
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
                shutil.copyfile(img_path, "web/level_overview/"+detected+".png")
                Path("levels/"+detected).mkdir(parents=True, exist_ok=True)
                shutil.copyfile(img_path, "levels/"+detected+"/"+Path(img_path).name)
                shutil.copyfile(img_path, "out/"+detected+"_"+Path(img_path).name)
                if "muOS" in str(img_path):
                    new_name = str(img_path).replace("muOS", detected)
                    print(new_name)
    


        except Exception as e:
            print(f"Error processing {img_path.name}: {e}")
    for level in Path("levels").iterdir():
        i=0
        for screenshot in Path(level).iterdir():
            if "muOS" in str(screenshot):
                shutil.copyfile(screenshot, Path(str(level)+"/"+str(i)+".png"))
                i +=1


if __name__ == "__main__":
    main()
