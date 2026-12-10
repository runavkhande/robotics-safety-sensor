"""Reference implementation for the report's camera-to-Arduino workflow.

Uses an OpenCV Darknet YOLO model. Model files are intentionally not included;
provide compatible config, weights, and class-name files on the command line.
"""

import argparse
import time

import cv2
import numpy as np
import serial


INPUT_SIZE = (416, 416)
RELAY_STOP = b"1"  # Matches the report's Arduino snippet: '1' writes HIGH.
RELAY_RUN = b"0"   # Matches the report's Arduino snippet: '0' writes LOW.


def parse_args():
    parser = argparse.ArgumentParser(description="Detect people and signal an Arduino relay controller.")
    parser.add_argument("--config", required=True, help="Darknet model .cfg file")
    parser.add_argument("--weights", required=True, help="Darknet model .weights file")
    parser.add_argument("--names", required=True, help="Class names text file, one class per line")
    parser.add_argument("--port", required=True, help="Arduino serial port, for example COM4")
    parser.add_argument("--camera", type=int, default=0, help="OpenCV camera index (default: 0)")
    parser.add_argument("--confidence", type=float, default=0.5, help="Person confidence threshold")
    parser.add_argument("--nms", type=float, default=0.4, help="Non-maximum suppression threshold")
    return parser.parse_args()


def detect_people(frame, net, output_layer_names, person_class, confidence_threshold, nms_threshold):
    height, width = frame.shape[:2]
    blob = cv2.dnn.blobFromImage(
        frame, 1.0 / 255.0, INPUT_SIZE, swapRB=True, crop=False
    )
    net.setInput(blob)
    outputs = net.forward(output_layer_names)

    boxes = []
    confidences = []
    for output in outputs:
        for detection in output:
            scores = detection[5:]
            class_id = int(np.argmax(scores))
            confidence = float(scores[class_id])
            if class_id != person_class or confidence < confidence_threshold:
                continue

            center_x = int(detection[0] * width)
            center_y = int(detection[1] * height)
            box_width = int(detection[2] * width)
            box_height = int(detection[3] * height)
            x = center_x - box_width // 2
            y = center_y - box_height // 2
            boxes.append([x, y, box_width, box_height])
            confidences.append(confidence)

    indices = cv2.dnn.NMSBoxes(boxes, confidences, confidence_threshold, nms_threshold)
    kept = np.asarray(indices).reshape(-1).astype(int) if len(indices) else []
    return [(boxes[i], confidences[i]) for i in kept]


def main():
    args = parse_args()
    with open(args.names, "r", encoding="utf-8") as names_file:
        class_names = [line.strip() for line in names_file if line.strip()]
    lowered_names = [name.lower() for name in class_names]
    if "person" not in lowered_names:
        raise ValueError("The class names file must contain a 'person' class.")
    person_class = lowered_names.index("person")

    net = cv2.dnn.readNetFromDarknet(args.config, args.weights)
    output_layer_names = net.getUnconnectedOutLayersNames()
    camera = cv2.VideoCapture(args.camera)
    if not camera.isOpened():
        raise RuntimeError(f"Could not open camera index {args.camera}.")

    relay = None
    try:
        relay = serial.Serial(args.port, 9600, timeout=0.2)
        # Opening an Arduino serial connection may reset the board.
        time.sleep(2)
        relay.write(RELAY_STOP)
        relay.flush()

        stop_latched = False
        while True:
            ok, frame = camera.read()
            if not ok:
                raise RuntimeError("Camera frame read failed; requesting relay stop.")

            detections = detect_people(
                frame,
                net,
                output_layer_names,
                person_class,
                args.confidence,
                args.nms,
            )
            person_present = bool(detections)
            if person_present:
                stop_latched = True

            # A detection latches the stop. Require an explicit operator reset
            # after the camera view is clear; never resume automatically.

            for (x, y, box_width, box_height), confidence in detections:
                cv2.rectangle(frame, (x, y), (x + box_width, y + box_height), (0, 0, 255), 2)
                cv2.putText(
                    frame,
                    f"person: {confidence:.2f}",
                    (x, max(20, y - 8)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 0, 255),
                    2,
                )

            if person_present:
                state = "PERSON DETECTED - STOP LATCHED"
            elif stop_latched:
                state = "AREA CLEAR - press r to re-arm"
            else:
                state = "AREA CLEAR - robot enabled"
            cv2.putText(frame, state, (12, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (20, 20, 20), 2)
            cv2.imshow("Robotics Safety Sensor", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("r") and not person_present:
                stop_latched = False
            elif key == ord("q"):
                break

            relay.write(RELAY_STOP if stop_latched else RELAY_RUN)
            relay.flush()
    finally:
        # Request stop on normal exit or processing error. Verify the relay's
        # active level and wiring before connecting it to any equipment.
        if relay is not None and relay.is_open:
            try:
                relay.write(RELAY_STOP)
                relay.flush()
            finally:
                relay.close()
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
