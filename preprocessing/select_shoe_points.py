
import cv2

image = cv2.imread("data/processed/shoe_02_final.png")

if image is None:
    raise FileNotFoundError("Processed image not found")

h, w = image.shape[:2]
scale = min(900 / max(h, w), 1.0)

preview = cv2.resize(
    image,
    (int(w * scale), int(h * scale))
)

points = []

def on_click(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        original_x = round(x / scale)
        original_y = round(y / scale)

        points.append([original_x, original_y])

        cv2.circle(preview, (x, y), 6, (0, 0, 255), -1)
        cv2.imshow("Select Shoes", preview)

        print(f"Point {len(points)}: [{original_x}, {original_y}]")

cv2.imshow("Select Shoes", preview)
cv2.setMouseCallback("Select Shoes", on_click)

print("Click BACK shoe first, then FRONT shoe.")
print("Press any key to close the window.")

cv2.waitKey(0)
cv2.destroyAllWindows()

print("Selected points:", points)
