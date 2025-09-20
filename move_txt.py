import os
import shutil

# Path to the main folder
base_dir = "food_images_general"
labels_dir = "labels"

# Create labels folder if it doesn't exist
if not os.path.exists(labels_dir):
    os.makedirs(labels_dir)

# Iterate through each subfolder in food_images_general
for food_folder in os.listdir(base_dir):
    food_path = os.path.join(base_dir, food_folder)

    # Only process directories
    if os.path.isdir(food_path):
        # Create corresponding folder in labels
        label_food_path = os.path.join(labels_dir, food_folder)
        os.makedirs(label_food_path, exist_ok=True)

        # Go through files in food folder
        for file in os.listdir(food_path):
            if file.endswith(".txt"):
                src = os.path.join(food_path, file)
                dst = os.path.join(label_food_path, file)
                shutil.move(src, dst)
                print(f"Moved: {src} -> {dst}")

print("✅ All txt files moved into labels folder with same structure.")
