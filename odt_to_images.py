import os
import sys
from zipfile import ZipFile
from PIL import Image
from io import BytesIO

# ----------------------------
# CONFIG
# ----------------------------
ODT_FILE = sys.argv[1]
OUTPUT_DIR = "extracted_objects"
# ----------------------------

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

with ZipFile(ODT_FILE, 'r') as odt_zip:
    # ODT images are typically in the 'Pictures/' directory within the zip
    image_files = [f for f in odt_zip.namelist() if f.startswith("Pictures/")]

    for image_file in image_files:
        if not image_file.endswith(('/', '\\')):  # Skip directories
            file_name = os.path.basename(image_file)
            output_path = os.path.join(OUTPUT_DIR, file_name)

            try:
                with odt_zip.open(image_file) as f_in:
                    image_data = f_in.read()
                    try:
                        img = Image.open(BytesIO(image_data))
                        img.save(output_path)
                        print(f"Extracted image: {file_name}")
                    except Exception:
                        # If PIL cannot open it, save as raw data
                        with open(output_path, "wb") as f_out:
                            f_out.write(image_data)
                        print(f"Saved raw image data (PIL failed): {file_name}")
            except Exception as e:
                print(f"Error extracting {file_name}: {e}")

print("Done! All ODT images extracted.")
