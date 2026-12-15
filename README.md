# Gomi Bunseki — Autonomous Waste Sorting System

An AI + robotics project that recognises household waste with a camera and sorts it by Japanese disposal category. Built by **Aye Nyein Khine** (iU – Professional University of Information and Management for Innovation, IOMT Lab).

```
SENSE  →  THINK  →  INDICATE / ACT  →  LEARN
camera    YOLOv8 +     LEDs now,         CSV log of
          category     robot arm next    every test
          table
```

## Current status

| Stage | What | Status |
|---|---|---|
| SENSE | EMEET SmartCam C960 (1080p, USB) | Done |
| THINK | Pre-trained YOLOv8n + waste category table | Done |
| INDICATE | Arduino Mega 2560 + LEDs over USB serial | Done (demo) |
| LEARN | Accuracy + inference-time test with CSV log | Baseline measured |
| THINK v2 | Custom YOLOv8 model (can, PET bottle, glass bottle, paper, food) | In progress |
| ACT | 6-DOF robot arm (MG996R servos, PCA9685) | Planned |

## How it works

1. **Camera** — OpenCV reads frames from the C960.
2. **Detection** — YOLOv8n finds objects (class, bounding box, confidence).
3. **Category** — `waste_categories.py` maps each class to a Tokyo-style category:

   | Category | Letter | LED | Examples |
   |---|---|---|---|
   | Combustible (燃やすごみ) | `C` | red (pin 9) | food, cloth, soft plastic |
   | Non-combustible (燃やさないごみ) | `U` | green (pin 8) | metal, ceramic, small electronics |
   | Recyclable (資源) | `R` | yellow (pin 11) | bottles, paper |
   | Mixed (more than one) | `B` | red + green + yellow | — |
   | Nothing | `N` | blue (pin 10) | — |

4. **Output** — Python sends one letter to the Arduino over USB serial (9600 baud); the Arduino lights the matching LED. If no letter arrives for 1 s, all LEDs turn off (safety timeout).

## Baseline results (pre-trained YOLOv8n)

Tested on 2026-12-15 with the EMEET C960 looking down at the desk, bright light, items placed on the desk. Raw data: [`results/results_c960.csv`](results/results_c960.csv).

![Baseline accuracy](results/baseline_accuracy.png)

| Object | Trials | Correct | Accuracy | Avg inference | COCO class? |
|---|---|---|---|---|---|
| Nothing (empty desk) | 42 | 42 | 100% | 33.8 ms | — |
| Bottle | 20 | 16 | 80% | 32.5 ms | yes |
| Paper | 20 | 12 | 60% | 35.7 ms | no (seen as "book") |
| Can | 20 | 3 | 15% | 32.5 ms | no |
| **Waste items only** | **60** | **31** | **51.7%** | | |

**Findings**
- No false detections on the empty desk.
- Objects that are COCO classes (bottle) are recognised well; objects that are not (can, paper) fail or only succeed by luck — the can was seen as a phone, clock or cup.
- A high confidence score is not accuracy: a can was detected as "cell phone" with 0.94 confidence.
- Speed is fine (~34 ms per frame, ~15 FPS for the whole loop). The limit is the model's knowledge, so a custom model is the next step.

## Files

| File | Purpose |
|---|---|
| `waste_categories.py` | One shared table: YOLO class → waste category → LED letter |
| `detect_led.py` | Live detection + Arduino LED output |
| `detect_led_measure.py` | Accuracy / inference-time test, saves a CSV log (`--no-arduino` for camera-only) |
| `camera_check.py` | Shows camera 0 and 1 side by side, to find the right `--source` |
| `capture_photos.py` | Takes training photos into `dataset_raw/<class>/` |
| `prepare_dataset.py` | Turns a Label Studio YOLO export into a train/val dataset + `waste.yaml` |
| `train_custom.py` | Fine-tunes YOLOv8n on your own photos, prints precision / recall / mAP |
| `led_indicator/led_indicator.ino` | Arduino sketch for the LEDs |
| `results/` | Test data (CSV) and charts |

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python camera_check.py                                   # find the camera number
python detect_led.py --port /dev/cu.usbmodemXXXX --source 0
python detect_led_measure.py --no-arduino --source 0 --object bottle --expected R --log results/results_c960.csv
```

`yolov8n.pt` is downloaded automatically by Ultralytics on the first run.

## Roadmap

- **Dec 2026 – Jan 2027:** custom YOLOv8 model (balanced photos with the C960, labelled in Label Studio), then repeat the same tests to compare before vs after.
- **Jan – Feb 2027:** build and test the robot arm on its own (10 fixed moves without error).
- **Mar 2027:** connect the AI to the arm (`C`/`U`/`R` → bin).
- **Later:** multi-object sorting test (sorting success rate), YOLOv11-Nano on Raspberry Pi 5, IoT monitoring, recycling integration.
