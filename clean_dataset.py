import os
import shutil
from PIL import Image

# =========================
# DATASET PATH
# =========================
dataset_path = "Hand gesture"

# Backup folder
backup_folder = "removed_images"

os.makedirs(backup_folder, exist_ok=True)

# Valid extensions
valid_extensions = (
    ".jpg",
    ".jpeg",
    ".png"
)

deleted_count = 0
checked_count = 0

print("Dataset cleaning started...\n")

# =========================
# LOOP FOLDERS
# =========================
for class_name in os.listdir(dataset_path):

    class_path = os.path.join(dataset_path, class_name)

    if not os.path.isdir(class_path):
        continue

    print(f"Checking: {class_name}")

    # Create backup subfolder
    backup_subfolder = os.path.join(
        backup_folder,
        class_name
    )

    os.makedirs(backup_subfolder, exist_ok=True)

    for filename in os.listdir(class_path):

        file_path = os.path.join(class_path, filename)

        checked_count += 1

        move_file = False

        # Unsupported file
        if not filename.lower().endswith(valid_extensions):
            move_file = True

        else:

            try:
                with Image.open(file_path) as img:
                    img.verify()

            except Exception:
                move_file = True

        # =========================
        # MOVE BAD FILE
        # =========================
        if move_file:

            try:

                new_path = os.path.join(
                    backup_subfolder,
                    filename
                )

                shutil.move(file_path, new_path)

                deleted_count += 1

                print(f"Moved: {file_path}")

            except Exception as e:
                print("Error:", e)

# =========================
# FINAL REPORT
# =========================
print("\nCleaning Complete")
print(f"Checked: {checked_count}")
print(f"Moved bad files: {deleted_count}")

print("\nBad files saved in:")
print(backup_folder)