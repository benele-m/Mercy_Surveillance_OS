The Architecture

The goal is to transform a raw video stream into a structured data feed of "Target Telemetry" (speed, position, and ID).

mercy-track/
├── core/
│   ├── detector.py       # YOLO11 + ByteTrack logic
│   ├── transformer.py    # Perspective warp & Coordinate math
│   └── filter.py         # Kalman filter implementation
├── data/                 # Raw logs and captured telemetry (JSON/CSV)
├── models/               # YOLO .pt weights
├── scripts/
│   └── setup_kafka.sh    # Quick start for your message broker
└── main.py               # The entry point

2. System Requirements & Installation
-Open your terminal. We need to install the heavy hitters: OpenCV (for the frames), Ultralytics (for the AI), and Kafka (for the data stream).

3. The "Headless" Concept: Perspective Warping

4. Your First "Hello World" Task