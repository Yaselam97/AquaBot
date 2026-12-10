import random
import json
import time


class BatterySensorDescriptor:

    def __init__(self):
        self.battery_value = 0.0
        self.unit = "%"
        self.timestamp = 0

    def measure(self):
        self.battery_value = random.uniform(0.0, 100.0)
        self.timestamp = int(time.time())

    def to_json(self):
        return json.dumps(self, default=lambda o: o.__dict__)

    def to_senml(self):
        return {
            "n": "battery",
            "v": self.battery_value,
            "t": self.timestamp,
            "u": "%",
            "bn": "irrigator-A1"
        }