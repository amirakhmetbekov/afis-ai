
import cv2

image = cv2.imread("data/processed/shoe_02_final.png")

if image is None:
    raise FileNotFoundError("Image not found")

h, w = image.shape[:2]
scale = min(900 / max(w, h), 1.0)

preview = cv2.resize(
    image,
    (round(w * scale), round(h * scale))
)

clicks = []
boxes = []

def on_click(event, x, y, flags, param):
    if event != cv2.EVENT_LBUTTONDOWN:
        return

    clicks.append((x, y))
    cv2.circle(preview, (x, y), 5, (0, 0, 255), -1)

    if len(clicks) == 2:
        (x1, y1), (x2, y2) = clicks

        box = [
            round(min(x1, x2) / scale),
            round(min(y1, y2) / scale),
            round(max(x1, x2) / scale),
            round(max(y1, y2) / scale)
        ]

        boxes.append(box)
        print(f"Shoe {len(boxes)} box: {box}")

        cv2.rectangle(
            preview,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            2
        )

        clicks.clear()

    cv2.imshow("Select Shoe Boxes", preview)

cv2.imshow("Select Shoe Boxes", preview)
cv2.setMouseCallback("Select Shoe Boxes", on_click)

print("First: select BACK shoe (2 corners)")
print("Second: select FRONT shoe (2 corners)")
print("Press any key when finished")

cv2.waitKey(0)
cv2.destroyAllWindows()

print("Selected boxes:", boxes)
