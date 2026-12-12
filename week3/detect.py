"""
detect.py — Detect and recognize faces in an image, a video file, or webcam.

Usage:
    python detect.py --image test_images/obama.jpg
    python detect.py --image test_images/biden.jpg --output output/biden_annotated.jpg
    python detect.py --video my_video.mp4 --output output/annotated_video.mp4
    python detect.py --webcam            (needs a webcam; press Q to quit)
    python detect.py --webcam 0 --no-display --output output/webcam.mp4

What it does:
  1. Finds every face in the frame with OpenCV's Haar cascade detector.
  2. Recognizes each face with the trained LBPH model (if one exists).
     Known faces get a green box + name, unknown faces a red box.
  3. Handles MULTIPLE faces in one frame.
  4. Saves the annotated image / video when --output is given.

If no trained model exists yet, the script still runs in detection-only
mode (every face is labelled "Unknown"). Train a model first with:
    python add_person.py --name obama --images test_images/obama.jpg
"""

import argparse
import os
import sys

import cv2

from recognize import (DEFAULT_THRESHOLD, FaceRecognizer, detect_faces,
                       draw_label, load_cascade)


def process_frame(frame, face_cascade, recognizer):
    """Detect + recognize every face in one frame; draw boxes + labels.

    Returns (annotated_frame, results) where results is a list of
    (name, distance, box) — distance is None in detection-only mode.
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    boxes = detect_faces(gray, face_cascade)
    results = []
    for box in boxes:
        x, y, w, h = box
        if recognizer is not None and recognizer.is_trained:
            name, distance = recognizer.predict(gray[y:y + h, x:x + w])
        else:
            name, distance = "Unknown", None
        draw_label(frame, box, name, distance)
        results.append((name, distance, box))
    return frame, results


def print_results(source, results):
    """Print a short summary of what was found."""
    if not results:
        print(f"[{source}] No faces found.")
        return
    print(f"[{source}] Found {len(results)} face(s):")
    for i, (name, distance, box) in enumerate(results, start=1):
        x, y, w, h = box
        score = f", distance={distance:.1f}" if distance is not None else ""
        print(f"  Face {i}: {name}{score} at x={x}, y={y}, w={w}, h={h}")


def detect_image(image_path, output_path, face_cascade, recognizer,
                 show=True):
    """Detect + recognize faces in one image file."""
    frame = cv2.imread(image_path)
    if frame is None:
        print(f"[ERROR] Could not read image: {image_path}")
        return False
    frame, results = process_frame(frame, face_cascade, recognizer)
    print_results(image_path, results)

    if output_path:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        cv2.imwrite(output_path, frame)
        print(f"[OK] Annotated image saved to {output_path}")

    if show:
        cv2.imshow("Face Detection - press any key to close", frame)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    return True


def detect_video(video_path, output_path, face_cascade, recognizer,
                 show=True):
    """Detect + recognize faces in a video file or webcam stream.

    video_path is a file path, or an integer camera index for webcam.
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"[ERROR] Could not open video source: {video_path}")
        return False

    writer = None
    if output_path:
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS) or 20.0
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        print(f"[OK] Writing annotated video to {output_path}")

    source_name = "webcam" if isinstance(video_path, int) else str(video_path)
    frame_count = 0
    total_faces = 0
    print(f"Processing {source_name}... (press Q to stop)")
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame, results = process_frame(frame, face_cascade, recognizer)
        frame_count += 1
        total_faces += len(results)
        if writer is not None:
            writer.write(frame)
        if show:
            cv2.imshow("Face Detection - press Q to quit", frame)
            if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q")):
                break

    cap.release()
    if writer is not None:
        writer.release()
    if show:
        cv2.destroyAllWindows()
    print(f"[OK] Done: {frame_count} frames, {total_faces} face detections.")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Detect and recognize faces (image, video or webcam).")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--image", help="Path to an image file (jpg/png).")
    group.add_argument("--video", help="Path to a video file (mp4/avi).")
    group.add_argument("--webcam", nargs="?", const=0, type=int, default=None,
                       help="Use webcam (optional camera index, default 0).")
    parser.add_argument("--output", help="Where to save the annotated result.")
    parser.add_argument("--cascade", help="Path to a Haar cascade XML file.")
    parser.add_argument("--model", default="models/face_model.yml",
                        help="Path to the trained LBPH model file.")
    parser.add_argument("--labels", default="models/labels.json",
                        help="Path to the labels file.")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD,
                        help="LBPH distance below this = known person "
                             f"(default {DEFAULT_THRESHOLD}).")
    parser.add_argument("--no-display", action="store_true",
                        help="Do not open a preview window (headless use).")
    args = parser.parse_args()

    face_cascade = load_cascade(args.cascade)

    # Load the recognizer if a trained model exists; otherwise run in
    # detection-only mode (faces are still found, just not named).
    recognizer = FaceRecognizer(model_path=args.model,
                                labels_path=args.labels,
                                threshold=args.threshold)
    if recognizer.load():
        print(f"[OK] Loaded trained model: {args.model} "
              f"({len(recognizer.id_to_name)} people: "
              f"{list(recognizer.name_to_id)})")
    else:
        print("[INFO] No trained model found — running in detection-only "
              "mode. Run add_person.py first to recognize known people.")
        recognizer = None

    show = not args.no_display
    if args.image:
        ok = detect_image(args.image, args.output, face_cascade, recognizer,
                          show=show)
    elif args.video:
        ok = detect_video(args.video, args.output, face_cascade, recognizer,
                          show=show)
    else:  # webcam
        ok = detect_video(args.webcam, args.output, face_cascade, recognizer,
                          show=show)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
