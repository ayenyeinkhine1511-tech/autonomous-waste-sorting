"""
detect_led_measure.py - Gomi Bunseki: accuracy + inference-time test  v2
Same detection and LED logic as detect_led.py, plus a CSV log for tests.

HOW TO TEST (one object, one lighting condition per run):
  python detect_led_measure.py --port /dev/cu.usbmodemXXXX \
      --object bottle --expected R --light bright

  --object    name of the real object you show (bottle, box, can, ...)
  --expected  the correct answer: C (combustible), U (non-combustible),
              R (recyclable), N (nothing)
  --light     lighting condition label (bright, dim, ...)

PRACTICE WITHOUT ARDUINO (MacBook built-in camera only):
  python detect_led_measure.py --no-arduino --object bottle --expected R --light bright
  -> saved to results_practice.csv (kept separate from the real test)

  In the window:
    SPACE = record ONE trial (move/replace the object between trials)
    q     = quit and print the summary

  Every trial is added to results.csv (open it in Excel / Numbers).
"""
import argparse
import csv
import os
import time
from datetime import datetime

import cv2
import serial
from ultralytics import YOLO

# Shared category table (edit it in waste_categories.py)
from waste_categories import CATEGORY, COLOR, decide

CSV_COLUMNS = ["timestamp", "setup", "object", "light", "expected", "sent", "correct",
               "detected_classes", "top_confidence", "inference_ms", "model_call_ms", "fps"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default=None, help="Arduino port, e.g. /dev/cu.usbmodem1101")
    ap.add_argument("--no-arduino", action="store_true",
                    help="practice mode: no Arduino, detection + timing only")
    ap.add_argument("--source", type=int, default=0)
    ap.add_argument("--conf", type=float, default=0.40)
    ap.add_argument("--object", required=True, help="real object shown, e.g. bottle")
    ap.add_argument("--expected", required=True, choices=["C", "U", "R", "B", "N"],
                    help="correct answer for this object")
    ap.add_argument("--light", default="bright", help="lighting label, e.g. bright / dim")
    ap.add_argument("--log", default=None)
    args = ap.parse_args()

    if args.no_arduino:
        arduino = None
        setup = "practice-no-arduino"
        log_path = args.log or "results_practice.csv"
        print("[INFO] Practice mode: no Arduino, LEDs are not used")
    else:
        if not args.port:
            raise SystemExit("Give --port /dev/cu.usbmodemXXXX, or use --no-arduino")
        arduino = serial.Serial(args.port, 9600, timeout=1)
        time.sleep(2)  # Arduino resets when the port opens
        setup = "c960-arduino"
        log_path = args.log or "results.csv"
        print("[INFO] Arduino connected on", args.port)

    model = YOLO("yolov8n.pt")
    wanted = [i for i, n in model.names.items() if n in CATEGORY]
    cap = cv2.VideoCapture(args.source, cv2.CAP_AVFOUNDATION)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    if not cap.isOpened():
        raise SystemExit("Camera not opened. Check --source index.")

    # Open the CSV log (write the header only if the file is new)
    new_file = not os.path.exists(log_path)
    log_file = open(log_path, "a", newline="")
    writer = csv.writer(log_file)
    if new_file:
        writer.writerow(CSV_COLUMNS)

    trials, correct_count = 0, 0
    prev_time, live_fps = time.time(), 0.0
    print(f"[INFO] Object={args.object}  expected={args.expected}  light={args.light}")
    print("[INFO] SPACE = record one trial, q = quit")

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

            # --- Inference time: measure ONLY the YOLO call ---
            t0 = time.perf_counter()
            res = model(frame, conf=args.conf, classes=wanted, imgsz=640, verbose=False)[0]
            model_call_ms = (time.perf_counter() - t0) * 1000
            inference_ms = res.speed.get("inference", 0.0)  # YOLO's own inference step

            found, names, top_conf = set(), [], 0.0
            for box in res.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                name = model.names[int(box.cls[0])]
                conf = float(box.conf[0])
                cat = CATEGORY[name]
                found.add(cat)
                names.append(name)
                top_conf = max(top_conf, conf)
                cv2.rectangle(frame, (x1, y1), (x2, y2), COLOR[cat], 2)
                cv2.putText(frame, f"{cat} | {name} {conf:.2f}",
                            (x1, max(y1 - 8, 20)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, COLOR[cat], 2)

            cmd = decide(found)
            if arduino:
                arduino.write(cmd.encode())

            now = time.time()
            inst = 1.0 / max(now - prev_time, 1e-6)
            live_fps = inst if live_fps == 0 else 0.9 * live_fps + 0.1 * inst
            prev_time = now

            acc_text = f"{correct_count}/{trials}" if trials else "0/0"
            cv2.putText(frame, f"Sample rate: {live_fps:.1f} FPS | Inference: {inference_ms:.0f} ms | Sent: {cmd}",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            cv2.putText(frame, f"{args.object} (expect {args.expected}, {args.light}) | correct {acc_text} | SPACE=record q=quit",
                        (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
            cv2.imshow("Gomi Bunseki - measure", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord(" "):
                is_correct = int(cmd == args.expected)
                trials += 1
                correct_count += is_correct
                writer.writerow([datetime.now().isoformat(timespec="seconds"),
                                 setup, args.object, args.light, args.expected, cmd, is_correct,
                                 ";".join(names) or "none", f"{top_conf:.2f}",
                                 f"{inference_ms:.1f}", f"{model_call_ms:.1f}", f"{live_fps:.1f}"])
                log_file.flush()
                print(f"[TRIAL {trials}] sent={cmd} expected={args.expected} "
                      f"{'OK' if is_correct else 'WRONG'}  inference={inference_ms:.1f} ms")
            elif key == ord("q"):
                break
    finally:
        if arduino:
            arduino.write(b"N")
            arduino.close()
        cap.release()
        cv2.destroyAllWindows()
        log_file.close()
        if trials:
            print(f"\n[SUMMARY] {args.object} / {args.light}: "
                  f"{correct_count}/{trials} correct = {100 * correct_count / trials:.1f}%")
            print(f"[SUMMARY] Results saved to {log_path}")


if __name__ == "__main__":
    main()
