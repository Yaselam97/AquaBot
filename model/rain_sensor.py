import random
import json
import time


class RainSensorDescriptor:

    def __init__(self):
        self.rain_value = 0.0
        self.unit = "mm"
        self.timestamp = 0

    def measure(self):
        self.rain_value = random.uniform(0.0, 100.0)
        self.timestamp = int(time.time())

    def to_json(self):
        return json.dumps(self, default=lambda o: o.__dict__)

    def to_senml(self):
        return {
            "n": "rain",
            "v": self.rain_value,
            "t": self.timestamp,
            "u": "mm",
            "bn": "irrigator-A1"
        }
