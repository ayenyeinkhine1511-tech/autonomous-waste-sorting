"""
train_custom.py - Gomi Bunseki: fine-tune YOLOv8n on your own waste photos.

Run:
  python train_custom.py --data waste_dataset/waste.yaml
  (quick test first:  python train_custom.py --data waste_dataset/waste.yaml --epochs 3)

Starts from the pre-trained yolov8n.pt (transfer learning) and uses the Mac GPU
(mps) when available. The trained model is saved as runs/waste/weights/best.pt
"""
import argparse

import torch
from ultralytics import YOLO


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="waste_dataset/waste.yaml")
    ap.add_argument("--epochs", type=int, default=100)
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--batch", type=int, default=8, help="lower it if the Mac runs out of memory")
    args = ap.parse_args()

    device = "mps" if torch.backends.mps.is_available() else "cpu"
    print(f"[INFO] Training on: {device}")

    model = YOLO("yolov8n.pt")  # start from the pre-trained model
    model.train(data=args.data, epochs=args.epochs, imgsz=args.imgsz, batch=args.batch,
                device=device, patience=20, project="runs", name="waste", exist_ok=True)

    # Evaluate the best model on the validation photos
    best = YOLO("runs/waste/weights/best.pt")
    m = best.val(data=args.data, device=device)
    print("\n[RESULT] Validation metrics (put these in your report):")
    print(f"   Precision : {m.box.mp:.3f}")
    print(f"   Recall    : {m.box.mr:.3f}")
    print(f"   mAP50     : {m.box.map50:.3f}")
    print(f"   mAP50-95  : {m.box.map:.3f}")
    print("[RESULT] Charts + confusion matrix: runs/waste/")
    print("[RESULT] Model file: runs/waste/weights/best.pt")


if __name__ == "__main__":
    main()
