from filterpy.kalman import KalmanFilter
import numpy as np

class TargetFilter:
    def __init__(self, dt=0.05):
        self.kf = KalmanFilter(dim_x=4, dim_z=2)
        self.kf.x = np.array([0., 0., 0., 0.]) # [x, y, vx, vy]
        self.kf.F = np.array([[1, 0, dt, 0],
                              [0, 1, 0, dt],
                              [0, 0, 1, 0],
                              [0, 0, 0, 1]])
        self.kf.H = np.array([[1, 0, 0, 0],
                              [0, 1, 0, 0]])
        self.kf.P *= 100.
        self.kf.R = np.array([[10, 0], [0, 10]]) # Measurement noise
        self.kf.Q = np.eye(4) * 0.1             # Process noise

    def update(self, x, y):
        self.kf.predict()
        self.kf.update(np.array([x, y]))
        return self.kf.x