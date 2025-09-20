import os
from pathlib import Path
from icrawler.builtin import GoogleImageCrawler, BingImageCrawler, BaiduImageCrawler

# CONFIGURATION
OUTPUT_DIR = "food_images_general"
NUM_IMAGES = 20      # images to keep per food
FETCH_EXTRA = 30     # fetch per query
MASTER_LIST = "generalized_food.txt"

SEARCH_VARIATIONS = [
    "{food} food"
]

ENGINES = [
    ("Google", GoogleImageCrawler),
    ("Bing", BingImageCrawler),
    ("Baidu", BaiduImageCrawler),
]

def load_food_list(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

def is_valid_image(file_path):
    """Check if image file exists and is larger than 1KB"""
    try:
        return os.path.exists(file_path) and os.path.getsize(file_path) > 1024
    except Exception:
        return False

def download_images():
    foods = load_food_list(MASTER_LIST)
    print(f"\n📋 Total foods: {len(foods)}")

    for food in foods:
        print(f"\n🔎 Searching images for: {food}")
        food_folder = Path(OUTPUT_DIR) / food
        food_folder.mkdir(parents=True, exist_ok=True)

        existing_images = list(food_folder.glob("*.jpg"))
        if len(existing_images) >= NUM_IMAGES:
            print(f"⏩ Skipping {food} (already has {len(existing_images)} images)")
            continue

        collected = len(existing_images)

        for engine_name, Engine in ENGINES:
            if collected >= NUM_IMAGES:
                break

            for variation in SEARCH_VARIATIONS:
                if collected >= NUM_IMAGES:
                    break

                query = variation.format(food=food)
                print(f"   🔍 {engine_name} query: {query}")

                temp_folder = food_folder / "_temp"
                temp_folder.mkdir(parents=True, exist_ok=True)

                crawler = Engine(storage={"root_dir": str(temp_folder)})
                crawler.crawl(
                    keyword=query,
                    max_num=FETCH_EXTRA,
                    filters={"type": "photo"},
                )

                # Move valid images
                for file_name in os.listdir(temp_folder):
                    src = temp_folder / file_name
                    if is_valid_image(src):
                        collected += 1
                        dst = food_folder / f"{collected:03d}.jpg"
                        os.rename(src, dst)
                        if collected >= NUM_IMAGES:
                            break

                # Clean up
                for leftover in os.listdir(temp_folder):
                    os.remove(temp_folder / leftover)
                os.rmdir(temp_folder)

        print(f"✅ Collected {collected}/{NUM_IMAGES} images for {food}")

if __name__ == "__main__":
    download_images()
    print("\n🎉 DONE: All foods crawled successfully!")
