"""
add_person.py — Register a new person so the recognizer can ID them later.

Two ways to add a person:
  1. From image files (works everywhere, no webcam needed):
         python add_person.py --name obama --images test_images/obama.jpg
         python add_person.py --name biden --images photo1.jpg photo2.jpg
  2. From a webcam (needs a webcam; press SPACE to capture a sample,
     Q when you have enough):
         python add_person.py --name ali --webcam --count 20

What it does:
  1. Finds the face in each photo / webcam frame (Haar cascade).
  2. Crops the face, converts it to grayscale, saves it under
     known_faces/<name>/sample_01.jpg, sample_02.jpg, ...
  3. Retrains the LBPH recognizer on ALL registered people and saves
     the model to models/face_model.yml (+ models/labels.json).

Tip: add 5-20 photos of the same person (different angles / light)
for the best recognition. One clear front-facing photo is enough
to start, but more samples = more reliable recognition.
"""

import argparse
import os
import sys

import cv2

from recognize import FACE_SIZE, FaceRecognizer, detect_faces, load_cascade


def save_face_sample(gray_face, person_dir, index):
    """Save one cropped grayscale face as known_faces/<name>/sample_XX.jpg."""
    os.makedirs(person_dir, exist_ok=True)
    filename = f"sample_{index:02d}.jpg"
    path = os.path.join(person_dir, filename)
    face = cv2.resize(gray_face, FACE_SIZE)
    cv2.imwrite(path, face)
    return path


def add_from_images(name, image_paths, face_cascade, known_faces_dir):
    """Register a person from one or more image files."""
    person_dir = os.path.join(known_faces_dir, name)
    saved = 0
    existing = len([f for f in os.listdir(person_dir)
                    if f.lower().endswith((".jpg", ".jpeg", ".png"))]) \
        if os.path.isdir(person_dir) else 0

    for image_path in image_paths:
        image = cv2.imread(image_path)
        if image is None:
            print(f"[WARN] Could not read {image_path}, skipping.")
            continue
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        boxes = detect_faces(gray, face_cascade)
        if not boxes:
            print(f"[WARN] No face found in {image_path}, skipping.")
            continue
        # If the photo has several faces, take the largest one.
        x, y, w, h = max(boxes, key=lambda box: box[2] * box[3])
        saved += 1
        path = save_face_sample(gray[y:y + h, x:x + w], person_dir,
                                existing + saved)
        print(f"[OK] Saved face sample: {path}")

    print(f"[OK] Added {saved} face sample(s) for '{name}'.")
    return saved


def add_from_webcam(name, count, face_cascade, known_faces_dir):
    """Register a person by capturing face samples from the webcam.

    Press SPACE to capture the face in the current frame, Q to stop.
    A sample is captured automatically every ~30 frames if you do
    nothing, so just move your head a little between captures.
    """
    person_dir = os.path.join(known_faces_dir, name)
    existing = len([f for f in os.listdir(person_dir)
                    if f.lower().endswith((".jpg", ".jpeg", ".png"))]) \
        if os.path.isdir(person_dir) else 0

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[ERROR] Could not open webcam (camera 0).")
        print("        Use --images instead if this computer has no webcam.")
        return 0

    print(f"Capturing {count} face samples for '{name}'.")
    print("SPACE = capture now | Q = stop early")
    saved = 0
    auto_timer = 0
    while saved < count:
        ok, frame = cap.read()
        if not ok:
            print("[ERROR] Failed to read from webcam.")
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        boxes = detect_faces(gray, face_cascade)
        for (x, y, w, h) in boxes:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 200, 0), 2)
        cv2.putText(frame, f"{name}: {saved}/{count} samples",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 200, 0), 2)
        cv2.imshow("Add Person - SPACE to capture, Q to quit", frame)

        key = cv2.waitKey(1) & 0xFF
        auto_timer += 1
        # Capture on SPACE, or automatically every ~30 frames (~1 second).
        if (key == ord(" ") or auto_timer >= 30) and boxes:
            x, y, w, h = max(boxes, key=lambda box: box[2] * box[3])
            saved += 1
            path = save_face_sample(gray[y:y + h, x:x + w], person_dir,
                                    existing + saved)
            print(f"[OK] Captured sample {saved}/{count}: {path}")
            auto_timer = 0
        if key in (ord("q"), ord("Q")):
            break

    cap.release()
    cv2.destroyAllWindows()
    print(f"[OK] Captured {saved} face sample(s) for '{name}'.")
    return saved


def main():
    parser = argparse.ArgumentParser(
        description="Register a new person for face recognition.")
    parser.add_argument("--name", required=True,
                        help="Name of the person (one word, e.g. obama).")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--images", nargs="+",
                       help="One or more image files of the person.")
    group.add_argument("--webcam", action="store_true",
                       help="Capture samples from the webcam.")
    parser.add_argument("--count", type=int, default=20,
                        help="How many webcam samples to capture "
                             "(default 20).")
    parser.add_argument("--known-faces", default="known_faces",
                        help="Folder where registered faces are stored.")
    parser.add_argument("--cascade", help="Path to a Haar cascade XML file.")
    parser.add_argument("--no-retrain", action="store_true",
                        help="Do not retrain the model after adding.")
    args = parser.parse_args()

    face_cascade = load_cascade(args.cascade)

    if args.images:
        saved = add_from_images(args.name, args.images, face_cascade,
                                args.known_faces)
    else:
        saved = add_from_webcam(args.name, args.count, face_cascade,
                                args.known_faces)

    if saved == 0:
        print("[ERROR] No face samples were saved — nothing to train.")
        sys.exit(1)

    if args.no_retrain:
        print("[INFO] Skipping training (--no-retrain). Run train step "
              "later with: python add_person.py --name <name> --images ...")
        sys.exit(0)

    # Retrain the recognizer on everyone registered so far.
    recognizer = FaceRecognizer()
    try:
        recognizer.train(args.known_faces, face_cascade)
    except RuntimeError as e:
        print(f"[ERROR] Training failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
