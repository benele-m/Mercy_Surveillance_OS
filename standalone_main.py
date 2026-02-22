import cv2
import numpy as np
import os
import time
from datetime import datetime
from ultralytics import YOLO
from core.transformer import CoordinateTransformer
from core.filter import TargetFilter

# --- MANAGER (Visual Focus) ---
class MercyManager:
    def __init__(self):
        self.base_dir = os.path.expanduser("~/mercy_data")
        self.snap_dir = os.path.join(self.base_dir, "snapshots")
        os.makedirs(self.snap_dir, exist_ok=True)
        self.last_snap_time = {}

    def trigger_visual_alert(self, track_id, speed, frame):
        current_time = time.time()
        # Still capture snapshots in the background for evidence
        if track_id not in self.last_snap_time or (current_time - self.last_snap_time[track_id] > 2.0):
            ts = datetime.now().strftime("%H-%M-%S")
            snap_path = os.path.join(self.snap_dir, f"alert_ID{track_id}_{ts}.jpg")
            cv2.imwrite(snap_path, frame)
            self.last_snap_time[track_id] = current_time

# --- INITIALIZATION ---
WINDOW_NAME = "MERCY_SURVEILLANCE_OS"
cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL) 

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

model = YOLO("yolo11n.pt")
transformer = CoordinateTransformer(640, 480)
manager = MercyManager() 
trackers = {}

# Performance/Alert Settings
SKIP_FRAMES = 3 
frame_count = 0
SPEED_LIMIT = 0.1 
last_results = None

try:
    while cap.isOpened():
        if cv2.getWindowProperty(WINDOW_NAME, cv2.WND_PROP_VISIBLE) < 1:
            break

        ret, frame = cap.read()
        if not ret: break

        frame_count += 1
        if frame_count % SKIP_FRAMES == 0:
            last_results = model.track(frame, persist=True, tracker="bytetrack.yaml", verbose=False)

        # Draw Calibration Zone (Semi-transparent)
        overlay = frame.copy()
        cv2.polylines(overlay, [transformer.src.astype(np.int32)], True, (0, 255, 0), 2)
        cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)

        if last_results and last_results[0].boxes.id is not None:
            boxes = last_results[0].boxes.xyxy.cpu().numpy()
            ids = last_results[0].boxes.id.cpu().numpy().astype(int)
            
            for box, track_id in zip(boxes, ids):
                x1, y1, x2, y2 = map(int, box)
                cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
                
                if transformer.is_inside_zone(cx, cy):
                    gx, gy = transformer.get_ground_pos(cx, cy)
                    if track_id not in trackers:
                        trackers[track_id] = TargetFilter(dt=SKIP_FRAMES/30.0)
                    
                    state = trackers[track_id].update(gx, gy)
                    speed = (np.sqrt(state[2]**2 + state[3]**2)) / 100 

                    if speed > SPEED_LIMIT:
                        # HIGH THREAT VISUALS
                        color = (0, 0, 255) # Tactical Red
                        thickness = 4
                        label = f"!! WARNING: {speed:.1f}m/s !!"
                        manager.trigger_visual_alert(track_id, speed, frame)
                    else:
                        # NORMAL TRACKING
                        color = (0, 255, 255) # Yellow
                        thickness = 2
                        label = f"ID:{track_id} {speed:.1f}m/s"
                else:
                    color, label, thickness = (100, 100, 100), "OUT_OF_ZONE", 1

                # Draw Bounding Box
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, thickness)
                
                # Header Label with high-contrast background
                label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
                cv2.rectangle(frame, (x1, y1 - 25), (x1 + label_size[0] + 10, y1), color, -1)
                cv2.putText(frame, label, (x1 + 5, y1 - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)

        cv2.imshow(WINDOW_NAME, frame)
        if cv2.waitKey(1) & 0xFF == ord('q'): break

finally:
    cap.release()
    cv2.destroyAllWindows()
