"""
camera_check.py - show camera 0 and camera 1 side by side, to find the C960.
Cover the C960 lens with your finger: the side that goes dark is the C960.
Press q to quit.
"""
import cv2
import numpy as np

caps = {i: cv2.VideoCapture(i, cv2.CAP_AVFOUNDATION) for i in (0, 1)}
blank = np.zeros((360, 640, 3), np.uint8)
print("[INFO] Showing camera 0 (left) and camera 1 (right). Press q to quit.")
while True:
    tiles = []
    for i, c in caps.items():
        ok, f = c.read()
        tile = cv2.resize(f, (640, 360)) if ok else blank.copy()
        cv2.rectangle(tile, (0, 0), (260, 50), (0, 0, 0), -1)
        cv2.putText(tile, f"camera {i}" + ("" if ok else " (no picture)"),
                    (10, 35), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 255), 2)
        tiles.append(tile)
    cv2.imshow("Camera check - cover the C960 lens", np.hstack(tiles))
    if cv2.waitKey(30) & 0xFF == ord("q"):
        break
for c in caps.values():
    c.release()
cv2.destroyAllWindows()
