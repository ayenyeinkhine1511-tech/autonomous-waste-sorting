"""
capture_photos.py - Gomi Bunseki: take training photos for the custom model.

Saves photos straight into:  dataset_raw/<class name>/<class name>_0001.jpg ...
No upload needed - the photos stay on this Mac, ready for labeling.

Run (one class at a time):
  python capture_photos.py --cls can
  python capture_photos.py --cls pet_bottle
  python capture_photos.py --cls paper
  (add --source 1 if the wrong camera opens; use the C960 at home)

In the window:
  SPACE = save one photo      q = quit
Tip: move / turn / swap the item between photos (angle, distance, light,
brand, with and without your hand). Aim for ~150 photos per class.
"""
import argparse
import os

import cv2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cls", required=True, help="class name, e.g. can, pet_bottle, paper")
    ap.add_argument("--source", type=int, default=0)
    ap.add_argument("--target", type=int, default=150, help="goal number of photos")
    args = ap.parse_args()

    folder = os.path.join("dataset_raw", args.cls)
    os.makedirs(folder, exist_ok=True)
    # continue numbering if photos already exist
    count = len([f for f in os.listdir(folder) if f.lower().endswith(".jpg")])

    cap = cv2.VideoCapture(args.source, cv2.CAP_AVFOUNDATION)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    if not cap.isOpened():
        raise SystemExit("Camera not opened. Try --source 1")

    print(f"[INFO] Saving to {folder}/   (already {count} photos)")
    print("[INFO] SPACE = save photo, q = quit")
    flash = 0
    bad_reads = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            bad_reads += 1  # camera may need a moment to start
            if bad_reads > 60:
                print('[ERROR] Camera gives no picture. Try another --source number.')
                break
            cv2.waitKey(50)
            continue
        bad_reads = 0
        view = frame.copy()  # draw text on a copy, so saved photos stay clean
        color = (0, 255, 0) if count < args.target else (0, 200, 255)
        cv2.putText(view, f"{args.cls}: {count}/{args.target}  |  SPACE=save  q=quit",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        if flash > 0:
            cv2.putText(view, "SAVED", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 255), 3)
            flash -= 1
        cv2.imshow("Gomi Bunseki - capture", view)

        key = cv2.waitKey(1) & 0xFF
        if key == ord(" "):
            count += 1
            path = os.path.join(folder, f"{args.cls}_{count:04d}.jpg")
            cv2.imwrite(path, frame)
            print(f"[SAVED] {path}")
            flash = 8
        elif key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print(f"[DONE] {args.cls}: {count} photos in {folder}/")


if __name__ == "__main__":
    main()
