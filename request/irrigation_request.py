import json
import time

class IrrigationRequestDescriptor:

    IRRIGATION_TYPE_LOW = "low_irrigation"
    IRRIGATION_TYPE_MEDIUM = "medium_irrigation"
    IRRIGATION_TYPE_HIGH = "high_irrigation"

    def __init__(self, irrigation_type):
        self.irrigation_type = irrigation_type
        self.timestamp = int(time.time())
        self.base_name = "irrigator-A1"

    def to_json(self):
        return json.dumps(self, default=lambda o: o.__dict__)

    def to_senml(self):
        return {
            "n": self.irrigation_type,
            "v": 1,
            "t": self.timestamp,
            "bn": self.base_name
        }

