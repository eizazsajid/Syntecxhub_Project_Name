"""
recognize.py — Face recognition logic for the Syntecxhub Week 3 project.

This module holds the reusable FaceRecognizer class used by both
detect.py (recognize faces) and add_person.py (train the recognizer).

Recognition approach: OpenCV LBPH (Local Binary Patterns Histograms).
The `face_recognition` library (dlib) was tried first, but dlib does not
build on this machine, so LBPH from opencv-contrib is used instead.
LBPH is a real, standard face-recognition algorithm: it compares the
texture pattern of a face with the patterns it was trained on and
returns a distance score — a smaller distance means a better match.
See README.md for details.
"""

import json
import os

import cv2
import numpy as np

# Face images are resized to this size before training / recognition.
# Every face must have the same size for LBPH to work.
FACE_SIZE = (200, 200)

# LBPH distance below this value counts as a known person.
# (Lower distance = better match. Above the threshold -> "Unknown".)
# Tuned on the test photos: same-person matches score ~38-47,
# strangers score ~70+, so 65 sits safely between the two.
DEFAULT_THRESHOLD = 65.0


class FaceRecognizer:
    """Wraps OpenCV's LBPH face recognizer with a name <-> id mapping."""

    def __init__(self, model_path="models/face_model.yml",
                 labels_path="models/labels.json",
                 threshold=DEFAULT_THRESHOLD):
        self.model_path = model_path
        self.labels_path = labels_path
        self.threshold = threshold
        self.model = None          # cv2.face_LBPHFaceRecognizer
        self.id_to_name = {}       # {0: "obama", 1: "biden", ...}
        self.name_to_id = {}       # {"obama": 0, "biden": 1, ...}

    # ------------------------------------------------------------------
    # Training
    # ------------------------------------------------------------------
    def train(self, known_faces_dir="known_faces", face_cascade=None):
        """Train the recognizer on every face in known_faces/<name>/*.jpg.

        Each sub-folder name is a person's name. Faces are detected with
        the Haar cascade, cropped, converted to grayscale and resized to
        FACE_SIZE before training. The trained model and the label
        mapping are saved to disk.
        """
        if face_cascade is None:
            face_cascade = load_cascade()

        faces = []   # list of grayscale face images (numpy arrays)
        labels = []  # list of integer ids, one per face
        self.id_to_name = {}
        self.name_to_id = {}
        next_id = 0

        for person_name in sorted(os.listdir(known_faces_dir)):
            person_dir = os.path.join(known_faces_dir, person_name)
            if not os.path.isdir(person_dir):
                continue
            self.name_to_id[person_name] = next_id
            self.id_to_name[next_id] = person_name
            person_id = next_id
            next_id += 1

            for filename in sorted(os.listdir(person_dir)):
                if not filename.lower().endswith((".jpg", ".jpeg", ".png")):
                    continue
                image_path = os.path.join(person_dir, filename)
                image = cv2.imread(image_path)
                if image is None:
                    print(f"[WARN] Could not read {image_path}, skipping.")
                    continue
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                detected = face_cascade.detectMultiScale(
                    gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))
                if len(detected) == 0:
                    print(f"[WARN] No face found in {image_path}, skipping.")
                    continue
                # If several faces are in a training photo, use the largest.
                x, y, w, h = max(detected, key=lambda box: box[2] * box[3])
                face = cv2.resize(gray[y:y + h, x:x + w], FACE_SIZE)
                faces.append(face)
                labels.append(person_id)

        if len(faces) == 0:
            raise RuntimeError(
                "No training faces found. Add people with add_person.py first.")

        self.model = cv2.face.LBPHFaceRecognizer_create()
        self.model.train(faces, np.array(labels))
        self.save()
        print(f"[OK] Trained on {len(faces)} face samples, "
              f"{len(self.id_to_name)} people: {list(self.name_to_id)}")
        return len(faces), len(self.id_to_name)

    def save(self):
        """Save the trained model and the id -> name mapping to disk."""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        self.model.write(self.model_path)
        with open(self.labels_path, "w") as f:
            json.dump({str(k): v for k, v in self.id_to_name.items()}, f, indent=2)
        print(f"[OK] Model saved to {self.model_path}")
        print(f"[OK] Labels saved to {self.labels_path}")

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------
    def load(self):
        """Load a previously trained model + labels. Returns True on success."""
        if not os.path.exists(self.model_path) or not os.path.exists(self.labels_path):
            return False
        self.model = cv2.face.LBPHFaceRecognizer_create()
        self.model.read(self.model_path)
        with open(self.labels_path) as f:
            raw = json.load(f)
        self.id_to_name = {int(k): v for k, v in raw.items()}
        self.name_to_id = {v: k for k, v in self.id_to_name.items()}
        return True

    @property
    def is_trained(self):
        return self.model is not None

    # ------------------------------------------------------------------
    # Recognition
    # ------------------------------------------------------------------
    def predict(self, face_roi_gray):
        """Recognize one cropped grayscale face.

        Returns (name, distance). If the distance is above the threshold
        the face is not a known person and name is "Unknown".
        """
        if self.model is None:
            raise RuntimeError("Recognizer is not trained/loaded yet.")
        face = cv2.resize(face_roi_gray, FACE_SIZE)
        label_id, distance = self.model.predict(face)
        if distance <= self.threshold:
            return self.id_to_name.get(label_id, "Unknown"), float(distance)
        return "Unknown", float(distance)


def load_cascade(cascade_path=None):
    """Load the Haar cascade face detector.

    Tries the cascade file shipped with this project first, then the
    one bundled with OpenCV (if present).
    """
    candidates = []
    if cascade_path:
        candidates.append(cascade_path)
    candidates.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "haarcascade_frontalface_default.xml"))
    candidates.append(os.path.join(cv2.data.haarcascades,
                                   "haarcascade_frontalface_default.xml"))

    for path in candidates:
        if path and os.path.exists(path):
            cascade = cv2.CascadeClassifier(path)
            if not cascade.empty():
                print(f"[OK] Loaded face detector: {path}")
                return cascade
    raise RuntimeError(
        "Could not load haarcascade_frontalface_default.xml. "
        "Make sure the file is in the project folder.")


def detect_faces(gray_image, face_cascade):
    """Detect all faces in a grayscale image.

    Returns a list of (x, y, w, h) bounding boxes.
    """
    faces = face_cascade.detectMultiScale(
        gray_image, scaleFactor=1.1, minNeighbors=5, minSize=(50, 50))
    return [(int(x), int(y), int(w), int(h)) for (x, y, w, h) in faces]


def draw_label(frame, box, name, distance=None):
    """Draw a bounding box + name label on a frame (in place).

    Known faces get a green box, unknown faces a red box.
    """
    x, y, w, h = box
    known = name != "Unknown"
    color = (0, 200, 0) if known else (0, 0, 255)  # BGR: green / red
    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
    text = name if distance is None else f"{name} ({distance:.1f})"
    (text_w, text_h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX,
                                          0.7, 2)
    cv2.rectangle(frame, (x, y - text_h - 10), (x + text_w, y), color, -1)
    cv2.putText(frame, text, (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (255, 255, 255), 2)
    return frame
