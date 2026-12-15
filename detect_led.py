"""
detect_led.py - YOLOv8 + Arduino LED check (Gomi Bunseki)  v2
Sends: C = combustible, U = non-combustible, R = recyclable,
       B = more than one category, N = nothing
Category table: waste_categories.py (edit it there)
Run: python detect_led.py --port /dev/cu.usbmodemXXXX --source 0
Press 'q' in the window to quit.
"""
import argparse
import time

import cv2
import serial
from ultralytics import YOLO

from waste_categories import CATEGORY, COLOR, decide


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", required=True)
    ap.add_argument("--source", type=int, default=0)
    ap.add_argument("--conf", type=float, default=0.40)
    args = ap.parse_args()

    arduino = serial.Serial(args.port, 9600, timeout=1)
    time.sleep(2)  # Arduino resets when the port opens
    print("[INFO] Arduino connected on", args.port)

    model = YOLO("yolov8n.pt")
    wanted = [i for i, n in model.names.items() if n in CATEGORY]
    print(f"[INFO] Looking for {len(wanted)} waste classes")
    cap = cv2.VideoCapture(args.source, cv2.CAP_AVFOUNDATION)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    if not cap.isOpened():
        raise SystemExit("Camera not opened. Check --source index.")

    prev_time, live_fps = time.time(), 0.0
    print("[INFO] Press 'q' in the window to quit.")
    try:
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
            res = model(frame, conf=args.conf, classes=wanted, imgsz=640, verbose=False)[0]
            found = set()
            for box in res.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                name = model.names[int(box.cls[0])]
                cat = CATEGORY[name]
                found.add(cat)
                cv2.rectangle(frame, (x1, y1), (x2, y2), COLOR[cat], 2)
                cv2.putText(frame, f"{cat} | {name} {float(box.conf[0]):.2f}",
                            (x1, max(y1 - 8, 20)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, COLOR[cat], 2)

            cmd = decide(found)
            arduino.write(cmd.encode())

            now = time.time()
            inst = 1.0 / max(now - prev_time, 1e-6)
            live_fps = inst if live_fps == 0 else 0.9 * live_fps + 0.1 * inst
            prev_time = now
            cv2.putText(frame, f"Sample rate: {live_fps:.1f} FPS | Sent to Arduino: {cmd}",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
            cv2.imshow("Gomi Bunseki - LED check", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        arduino.write(b"N")
        arduino.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
