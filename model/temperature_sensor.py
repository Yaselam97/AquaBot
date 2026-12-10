import random
import json
import time


class TemperatureSensorDescriptor:

    def __init__(self):
        self.temperature_value = 0.0
        self.unit = "°C"
        self.timestamp = 0

    def measure(self):
        self.temperature_value = random.uniform(0.0, 50.0)
        self.timestamp = int(time.time())

    def to_json(self):
        return json.dumps(self, default=lambda o: o.__dict__)

    def to_senml(self):
        return {
            "n": "temperature",
            "v": self.temperature_value,
            "t": self.timestamp,
            "u": "°C",
            "bn": "irrigator-A1"
        }
    

