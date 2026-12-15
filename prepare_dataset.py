"""
prepare_dataset.py - Gomi Bunseki: turn a Label Studio "YOLO" export into a
training dataset (80% train / 20% val) and write waste.yaml.

Run (after exporting from Label Studio and unzipping):
  python prepare_dataset.py --export ~/Downloads/project-1-at-XXXX
Result:
  waste_dataset/images/train, images/val, labels/train, labels/val, waste.yaml
"""
import argparse
import os
import random
import shutil
from collections import Counter

IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--export", required=True, help="unzipped Label Studio YOLO export folder")
    ap.add_argument("--out", default="waste_dataset")
    ap.add_argument("--val", type=float, default=0.2, help="share of photos for validation")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    exp = os.path.expanduser(args.export)
    img_dir, lbl_dir = os.path.join(exp, "images"), os.path.join(exp, "labels")
    classes_file = os.path.join(exp, "classes.txt")
    for p in (img_dir, lbl_dir, classes_file):
        if not os.path.exists(p):
            raise SystemExit(f"Not found: {p}  (is this the unzipped YOLO export?)")
    classes = [c.strip() for c in open(classes_file) if c.strip()]

    images = sorted(f for f in os.listdir(img_dir) if os.path.splitext(f)[1].lower() in IMG_EXT)
    if not images:
        raise SystemExit("No images found in the export.")
    random.Random(args.seed).shuffle(images)
    n_val = max(1, int(len(images) * args.val))
    split = {"val": images[:n_val], "train": images[n_val:]}

    if os.path.exists(args.out):
        raise SystemExit(f"{args.out}/ already exists - rename or move it first.")
    box_count = {"train": Counter(), "val": Counter()}
    for part, files in split.items():
        os.makedirs(os.path.join(args.out, "images", part))
        os.makedirs(os.path.join(args.out, "labels", part))
        for f in files:
            stem = os.path.splitext(f)[0]
            shutil.copy2(os.path.join(img_dir, f), os.path.join(args.out, "images", part, f))
            src_lbl = os.path.join(lbl_dir, stem + ".txt")
            dst_lbl = os.path.join(args.out, "labels", part, stem + ".txt")
            if os.path.exists(src_lbl):
                shutil.copy2(src_lbl, dst_lbl)
                for line in open(src_lbl):
                    if line.strip():
                        box_count[part][classes[int(line.split()[0])]] += 1
            else:
                open(dst_lbl, "w").close()  # photo with no objects (background)

    yaml_path = os.path.join(args.out, "waste.yaml")
    with open(yaml_path, "w") as y:
        y.write(f"path: {os.path.abspath(args.out)}\n")
        y.write("train: images/train\nval: images/val\n")
        y.write("names:\n")
        for i, c in enumerate(classes):
            y.write(f"  {i}: {c}\n")

    print(f"[DONE] {len(split['train'])} train photos, {len(split['val'])} val photos")
    print("[CHECK] Labelled boxes per class (keep these roughly equal!):")
    for c in classes:
        print(f"   {c:15s} train={box_count['train'][c]:4d}   val={box_count['val'][c]:4d}")
    print(f"[NEXT] python train_custom.py --data {yaml_path}")


if __name__ == "__main__":
    main()
