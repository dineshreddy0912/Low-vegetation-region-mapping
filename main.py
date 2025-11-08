import cv2
import numpy as np
import matplotlib.pyplot as plt
from google.colab import files

# ===================================
# STEP 1 — Upload and read the image
# ===================================
print("Upload your aerial image:")
uploaded = files.upload()
image_path = list(uploaded.keys())[0]

img = cv2.imread(image_path)
img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

plt.figure(figsize=(8, 6))
plt.imshow(img)
plt.title("Step 1: Original Image")
plt.axis("off")
plt.show()

# ===================================
# STEP 2 — Convert to HSV and isolate green
# ===================================
hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
lower_green = np.array([25, 40, 20])
upper_green = np.array([90, 255, 255])
mask_green = cv2.inRange(hsv, lower_green, upper_green)

plt.figure(figsize=(8, 6))
plt.imshow(mask_green, cmap='gray')
plt.title("Step 2: Green Areas Mask")
plt.axis("off")
plt.show()

# ===================================
# STEP 3 — Invert mask to get "non-green" (empty) areas
# ===================================
mask_empty = cv2.bitwise_not(mask_green)

plt.figure(figsize=(8, 6))
plt.imshow(mask_empty, cmap='gray')
plt.title("Step 3: Inverted Mask (Empty Areas)")
plt.axis("off")
plt.show()

# ===================================
# STEP 4 — Clean up noise using morphological operations
# ===================================
kernel = np.ones((5, 5), np.uint8)
mask_empty_open = cv2.morphologyEx(mask_empty, cv2.MORPH_OPEN, kernel)
mask_empty_clean = cv2.morphologyEx(mask_empty_open, cv2.MORPH_CLOSE, kernel)

plt.figure(figsize=(12, 6))
plt.subplot(1, 2, 1)
plt.imshow(mask_empty_open, cmap='gray')
plt.title("Step 4a: After Opening (Noise Removed)")
plt.axis("off")

plt.subplot(1, 2, 2)
plt.imshow(mask_empty_clean, cmap='gray')
plt.title("Step 4b: After Closing (Cleaned Mask)")
plt.axis("off")
plt.show()

# ===================================
# STEP 5 — Find and filter contours
# ===================================
contours, _ = cv2.findContours(mask_empty_clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

min_area = 500  # adjust threshold as needed
filtered_contours = [cnt for cnt in contours if cv2.contourArea(cnt) > min_area]

print(f"Total contours found: {len(contours)}")
print(f"Contours after filtering (area > {min_area}): {len(filtered_contours)}")

mask_filtered = np.zeros_like(mask_empty_clean)
cv2.drawContours(mask_filtered, filtered_contours, -1, 255, -1)

plt.figure(figsize=(8, 6))
plt.imshow(mask_filtered, cmap='gray')
plt.title("Step 5: Filtered Empty Areas (Small Regions Removed)")
plt.axis("off")
plt.show()

# ===================================
# STEP 6 — Find largest contour and centroid
# ===================================
marked = img.copy()
if filtered_contours:
    largest_contour = max(filtered_contours, key=cv2.contourArea)
    M = cv2.moments(largest_contour)
    if M["m00"] != 0:
        cx = int(M["m10"] / M["m00"])
        cy = int(M["m01"] / M["m00"])
    else:
        cx, cy = 0, 0

    # Draw contours
    cv2.drawContours(marked, filtered_contours, -1, (0, 0, 255), 2)
    cv2.drawContours(marked, [largest_contour], -1, (255, 0, 0), 3)

    # Draw small dot (like a writing point)
    cv2.circle(marked, (cx, cy), 2, (255, 0, 0), -1)

    # Center of image
    h, w, _ = img.shape
    center_x, center_y = w // 2, h // 2
    cv2.circle(marked, (center_x, center_y), 2, (0, 255, 0), -1)

    # Create dashed line between image center and polygon center
    num_dashes = 30
    for i in range(num_dashes + 1):
        t1 = i / num_dashes
        t2 = (i + 0.5) / num_dashes
        x1 = int(center_x + t1 * (cx - center_x))
        y1 = int(center_y + t1 * (cy - center_y))
        x2 = int(center_x + t2 * (cx - center_x))
        y2 = int(center_y + t2 * (cy - center_y))
        cv2.line(marked, (x1, y1), (x2, y2), (255, 255, 0), 1)

    # Add text label
    text_x = int(center_x + 0.5 * (cx - center_x))
    text_y = int(center_y + 0.5 * (cy - center_y))
    cv2.putText(marked, "Path", (text_x + 10, text_y - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1, cv2.LINE_AA)
else:
    print("No valid contours found.")

# ===================================
# STEP 7 — Final Display
# ===================================
plt.figure(figsize=(10, 7))
plt.imshow(marked)
plt.title("Step 7: Largest Empty Region, Center, and Path")
plt.axis("off")
plt.show() i wanI want to add this into linkdin so can you write discription for this
