# Face Detection & Recognition — Syntecxhub Week 3, Project 1

Detect faces in images, video files, or webcam — and **recognize known
people by name** — using Python + OpenCV. Multiple faces in one frame
are all detected and labelled.

Built for the Syntecxhub Virtual AI Internship (Week 3, Project 1).
Author: Eizaz Sajid.

## What the project does (task requirements)

| Requirement (from the task PDF) | How it is done here |
|---|---|
| Detect faces in images / video (Haar cascades or DNN) | Haar cascade (`haarcascade_frontalface_default.xml`) in `detect.py` |
| Recognize known faces (embeddings / `face_recognition` library) | OpenCV **LBPH recognizer** (`recognize.py`) — see note below |
| Draw bounding boxes + labels; handle multiple faces | Green box + name for known faces, red box + "Unknown" for strangers; every face in the frame is processed |
| Script to add new people (capture & register faces) | `add_person.py` — from image files or from webcam |

## Why LBPH instead of the `face_recognition` library

The task suggests the `face_recognition` library, so it was tried first:
`pip install face_recognition` was run on this machine (Python 3.12).
It needs **dlib**, and dlib has no pre-built wheel for this setup, so pip
tried to compile it from source — the build failed (it needs CMake, a
C++ compiler and a lot of RAM/time). So this project uses OpenCV's
built-in **LBPH (Local Binary Patterns Histograms) recognizer** instead.
LBPH is a real, standard face-recognition algorithm: it learns the
texture pattern of each registered face and matches new faces against
them, returning a distance score (smaller distance = better match).
No extra install is needed — it ships with `opencv-contrib-python`.

## Project structure

```
face-detection-recognition/
├── detect.py                  # Main script: detect + recognize (image / video / webcam)
├── recognize.py               # Recognition logic: FaceRecognizer class (LBPH)
├── add_person.py              # Register a new person + retrain the model
├── requirements.txt           # Python packages to install
├── README.md                  # This file
├── haarcascade_frontalface_default.xml   # Face detector (shipped, OpenCV data)
├── known_faces/               # Registered people: known_faces/<name>/sample_XX.jpg
│   ├── obama/
│   └── biden/
├── models/                    # Trained recognizer (created by add_person.py)
│   ├── face_model.yml
│   └── labels.json
├── test_images/               # Sample photos for testing
│   ├── obama.jpg              # Official Obama portrait (1 face)
│   ├── biden.jpg              # Official Biden portrait (1 face)
│   ├── lena.jpg               # Classic test photo (1 face)
│   ├── group_3faces.jpg       # obama + biden + lena side by side (3 faces)
│   └── test_video.mp4         # 3-second video made from the group image
├── output/                    # Annotated results (proof the code works)
│   ├── obama_annotated.jpg
│   ├── biden_annotated.jpg
│   ├── lena_annotated.jpg
│   ├── group_annotated.jpg    # 3 faces in one frame, all labelled
│   ├── *_detect_only.jpg      # Detection-only runs (before training)
│   └── test_video_annotated.mp4
└── venv/                      # Python virtual environment (local only)
```

## Setup

```bash
# 1. Go to the project folder
cd face-detection-recognition

# 2. Create a virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install the packages
pip install -r requirements.txt
```

## How to use

### 1. Add a new person (register + train)

From photo(s) — works on any computer, no webcam needed:

```bash
python add_person.py --name obama --images test_images/obama.jpg
python add_person.py --name biden --images test_images/biden.jpg
```

From webcam — captures 20 face samples, then trains:

```bash
python add_person.py --name ali --webcam --count 20
```

After adding, the model is retrained automatically and saved to
`models/face_model.yml` (+ `models/labels.json`).

### 2. Detect + recognize faces in an image

```bash
python detect.py --image test_images/obama.jpg --output output/obama_annotated.jpg
```

### 3. Detect + recognize faces in a video file

```bash
python detect.py --video my_video.mp4 --output output/annotated.mp4
```

### 4. Live webcam mode

```bash
python detect.py --webcam
```

Press **Q** to stop. (Webcam code is complete, but could not be tested
live on this machine — it has no webcam. See "What was tested" below.)

### Options

| Option | Meaning |
|---|---|
| `--output PATH` | Save the annotated image / video |
| `--threshold N` | LBPH distance below N = known person (default 65). Lower = stricter. |
| `--no-display` | Don't open a preview window (for servers / headless use) |
| `--webcam 1` | Use camera index 1 instead of 0 |

## How recognition works (short version)

1. **Detect** — the Haar cascade scans the image and finds face boxes.
2. **Crop + normalize** — each face is cropped, made grayscale and resized
   to 200×200 pixels.
3. **Recognize** — LBPH compares the face pattern with the patterns it
   learned during training and returns a distance score.
4. **Label** — distance ≤ 65 → the person's name (green box);
   distance > 65 → "Unknown" (red box).

## What was tested (on this machine, 6 Dec 2026)

All tests were run with image files — **this machine has no webcam, so
webcam mode could not be tested live**. The webcam code follows the same
`detect.py` / `add_person.py` functions used in the tested file modes.

| Test | Result |
|---|---|
| `detect.py --image test_images/obama.jpg` (detection only, no model yet) | ✅ 1 face found |
| `detect.py --image test_images/biden.jpg` (detection only) | ✅ 1 face found (Biden) |
| `detect.py --image test_images/lena.jpg` (detection only) | ✅ 1 face found |
| `add_person.py --name obama --images test_images/obama.jpg` | ✅ 1 sample saved, model trained |
| `add_person.py --name biden --images test_images/biden.jpg` | ✅ 1 sample saved, model retrained (2 people) |
| `detect.py --image test_images/obama.jpg` (after training) | ✅ Recognized as **obama**, distance 47.4 |
| `detect.py --image test_images/biden.jpg` (after training) | ✅ Recognized as **biden**, distance 41.9 |
| `detect.py --image test_images/lena.jpg` (after training) | ✅ Correctly **Unknown**, distance 70.3 (not registered) |
| `detect.py --image test_images/group_3faces.jpg` (3 faces in one frame) | ✅ All 3 found: **obama** 37.9, **biden** 37.8, **Unknown** 78.2 |
| `detect.py --video test_images/test_video.mp4` (30 frames) | ✅ 90 face detections (3 per frame), annotated video saved |
| Webcam mode (`--webcam`) | ⚠️ Code complete, **not tested** — no webcam on this machine |

Annotated proof images are in `output/` (see list in the structure above).

## Troubleshooting

- **`cv2.face` not found / `module 'cv2' has no attribute 'face'`** —
  you installed `opencv-python` instead of `opencv-contrib-python`.
  Run: `pip uninstall opencv-python && pip install opencv-contrib-python-headless`
- **"No face found" when adding a person** — use a clear, front-facing
  photo with good light. The face must be at least ~50×50 pixels.
- **A known person shows as "Unknown"** — add more photos of that person
  (different angles / light) and retrain; or raise `--threshold` a little
  (e.g. `--threshold 80`).
- **A stranger is recognized as someone known** — lower `--threshold`
  (e.g. `--threshold 55`) and add more training photos.

## Test images — source

- `obama.jpg` / `biden.jpg` — standard test photos from the
  `face_recognition` library examples (public domain, U.S. government
  photos). Used only to test the code.
- `lena.jpg` — the classic "Lena" test image from the OpenCV samples.
