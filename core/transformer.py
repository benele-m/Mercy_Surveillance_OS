import cv2
import numpy as np

class CoordinateTransformer:
    def __init__(self, frame_w, frame_h):
        # Let's push these to the limits of the frame
        # Order: Top-Left, Top-Right, Bottom-Right, Bottom-Left
        
        horizon_line = frame_h * 0.2  # How high the box starts (20% from top)
        bottom_line = frame_h * 0.98  # How low the box goes (98% from top)
        side_margin = frame_w * 0.02  # 2% margin from the sides
        
        self.src = np.array([
            [frame_w * 0.1, horizon_line],  # Top-Left
            [frame_w * 0.9, horizon_line],  # Top-Right
            [frame_w - side_margin, bottom_line], # Bottom-Right
            [side_margin, bottom_line]      # Bottom-Left
        ], dtype=np.float32)
        
        # Mapping to a larger 5x5 meter virtual floor for better speed resolution
        self.width, self.height = 500, 500
        self.dst = np.float32([
            [0, 0], [self.width, 0], 
            [self.width, self.height], [0, self.height]
        ])
        
        self.M = cv2.getPerspectiveTransform(self.src, self.dst)

    def is_inside_zone(self, x, y):
        result = cv2.pointPolygonTest(self.src, (float(x), float(y)), False)
        return result >= 0

    def get_ground_pos(self, x, y):
        point = np.array([[[x, y]]], dtype=np.float32)
        transformed = cv2.perspectiveTransform(point, self.M)
        return transformed[0][0]