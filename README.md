# Robotics Safety Sensor

This is a group project made by four people. It uses a USB camera and computer vision to detect people in a robotics work area. The report describes sending the detection status from a computer to an Arduino Uno, which controls a relay to request a stop.

## Project files

- `src/human_detection.py` — reconstructed OpenCV reference implementation for person detection and serial status messages.
- `src/arduino_relay_controller.ino` — reconstructed Arduino Uno reference implementation for receiving status messages and driving a relay output.
- `assets/block-diagram.jpg` — system block diagram extracted from the report.
- `assets/circuit-diagram.jpg` — Arduino Uno and relay circuit diagram extracted from the report.
- `assets/arduino-relay-enclosure-1.png` — Arduino Uno and relay module mounted in the project enclosure.
- `assets/arduino-relay-enclosure-2.png` — second view of the Arduino and relay enclosure.
- `assets/rotary-sensor-board.jpg` — close-up of the rotary sensor board.
- `assets/rotary-sensor-board-closeup-1.jpg` and `assets/rotary-sensor-board-closeup-2.jpg` — additional prototype board details.
- `requirements.txt` — Python packages used by the reference implementation.

## Source notes

The report provides only partial, corrupted code snippets. It does not include complete original Python or Arduino source files, model configuration, trained weights, or class-name data. The two code files in this repository are reconstructed reference implementations based on the snippets and described workflow; they are not the original source or a verified safety controller.

The report's Arduino excerpt uses pin 12 and serial commands `1` and `0`. The reference sketch preserves that mapping and adds a one-second communication timeout. The relay's active level and the robot's wiring must be confirmed on the actual hardware.

The full report is not included because it contains a student ID and other identifying details. No student names or IDs are listed here.

## Setup

1. Install the Python packages with `pip install -r requirements.txt`.
2. Provide a compatible Darknet YOLO configuration file, weights file, and class names file locally. These model files are not included in the repository.
3. Upload `src/arduino_relay_controller.ino` to an Arduino Uno and confirm its serial port and relay wiring.
4. Run the camera program, replacing the file names and `COM4` with your local model files and Arduino port:

   ```text
   python src/human_detection.py --config yolov3.cfg --weights yolov3.weights --names coco.names --port COM4
   ```

Press `q` in the preview window to quit. On exit or a camera-processing error, the Python program sends the stop command when serial communication is available.

## Safety

This is an educational prototype, not a certified safety system. Camera detection can miss people, and relay failures or wiring errors can leave equipment energized. Do not use this project as the sole protection for people working near robots. Use a certified safety-rated interlock and have the relay polarity, wiring, and stop behavior reviewed by a qualified supervisor before any hardware demonstration.




