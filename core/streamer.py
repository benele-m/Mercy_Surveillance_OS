from confluent_kafka import Producer
import json

class TelemetryStreamer:
    def __init__(self, broker='localhost:9092'):
        try:
            self.producer = Producer({'bootstrap.servers': broker})
            self.topic = 'drone_telemetry'
        except Exception as e:
            print(f"Kafka Connection Failed: {e}")

    def send_telemetry(self, track_id, pos, speed):
        data = {
            "node": "LAPD-NODE-01",
            "id": int(track_id),
            "x": round(float(pos[0]), 1),
            "y": round(float(pos[1]), 1),
            "vel_ms": round(float(speed), 2)
        }
        self.producer.produce(self.topic, json.dumps(data).encode('utf-8'))
        self.producer.poll(0)

    def close(self):
        self.producer.flush()