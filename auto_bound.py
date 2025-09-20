# INPUT_DIR = f'E:\JOB\Freelance\MyFitnessPal\FoodCalorieDetection\\food_images_general\\rice'
import cv2
import os

INPUT_DIR = f'E:\JOB\Freelance\MyFitnessPal\FoodCalorieDetection\\food_images_general\\rice'
OUTPUT_LABELS = "labels"
DEBUG_DIR = "debug"
EDGE_DEBUG = os.path.join(DEBUG_DIR, "edges")
ORIG_DEBUG = os.path.join(DEBUG_DIR, "original")
CLASS_ID = 0

os.makedirs(OUTPUT_LABELS, exist_ok=True)
os.makedirs(EDGE_DEBUG, exist_ok=True)
os.makedirs(ORIG_DEBUG, exist_ok=True)

def process_image(image_path, output_txt, edge_debug_path, orig_debug_path):
    img = cv2.imread(image_path)
    h, w = img.shape[:2]

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # --- Adaptive threshold ---
    edges = cv2.adaptiveThreshold(
        blurred, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        11, 2
    )

    # --- Fallback to Canny if adaptive threshold fails ---
    if cv2.countNonZero(edges) < 50:  
        edges = cv2.Canny(blurred, 50, 150)

    # --- Morphological cleanup ---
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    edges = cv2.morphologyEx(edges, cv2.MORPH_OPEN, kernel, iterations=1)
    edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel, iterations=2)

    # --- Contours ---
    contours, _ = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    if not contours:
        return False

    min_area = (h * w) * 0.002  # 0.2% instead of 2%
    valid_contours = [c for c in contours if cv2.contourArea(c) > min_area]

    # If nothing passes the filter, take the single largest contour
    if not valid_contours:
        valid_contours = [max(contours, key=cv2.contourArea)]

    # --- Save YOLO labels ---
    with open(output_txt, "w") as f:
        for c in valid_contours:
            x, y, bw, bh = cv2.boundingRect(c)

            # normalize
            x_center = (x + bw / 2) / w
            y_center = (y + bh / 2) / h
            norm_w = bw / w
            norm_h = bh / h

            f.write(f"{CLASS_ID} {x_center:.6f} {y_center:.6f} {norm_w:.6f} {norm_h:.6f}\n")

            # Debug drawings
            cv2.rectangle(edges, (x, y), (x + bw, y + bh), (255, 255, 255), 2)
            cv2.rectangle(img, (x, y), (x + bw, y + bh), (0, 255, 0), 2)

    cv2.imwrite(edge_debug_path, edges)
    cv2.imwrite(orig_debug_path, img)
    return True


for file in os.listdir(INPUT_DIR):
    if file.lower().endswith((".jpg", ".png", ".jpeg")):
        img_path = os.path.join(INPUT_DIR, file)
        txt_path = os.path.join(OUTPUT_LABELS, os.path.splitext(file)[0] + ".txt")
        edge_debug_path = os.path.join(EDGE_DEBUG, file)
        orig_debug_path = os.path.join(ORIG_DEBUG, file)

        if process_image(img_path, txt_path, edge_debug_path, orig_debug_path):
            print(f"✅ Annotated {file}")
        else:
            print(f"⚠️ Failed on {file}")

