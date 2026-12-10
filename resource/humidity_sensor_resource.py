import random
import json
import time
import paho.mqtt.client as mqtt

class HumiditySensorResource:
    def __init__(self, name, unit="%", mqtt_topic="iot/sensor/humidity"):
        self.name = name
        self.unit = unit
        self.mqtt_topic = mqtt_topic
        self.value = 0

    def measure(self):
        self.value = round(random.uniform(0, 100), 2)  # Simula valori realistici per l'umidità
        print(f"{self.name} measured value: {self.value} {self.unit}")

    def to_json(self):
        return {
            "sensor_name": self.name,
            "value": self.value,
            "unit": self.unit,
            "timestamp": int(time.time())
        }

    def to_senml(self):
        return {
            "n": self.name,
            "v": self.value,
            "t": int(time.time()),
            "u": self.unit
        }

    def publish(self, mqtt_client):
        payload_json = json.dumps(self.to_json())
        payload_senml = json.dumps(self.to_senml())

        mqtt_client.publish(self.mqtt_topic, payload_json)
        print(f"Published JSON to {self.mqtt_topic}: {payload_json}")

        mqtt_client.publish(self.mqtt_topic, payload_senml)
        print(f"Published SenML to {self.mqtt_topic}: {payload_senml}")

# Esempio di utilizzo
if __name__ == "__main__":
    mqtt_client = mqtt.Client()
    mqtt_client.connect("localhost", 1883, 60)

    humidity_sensor = HumiditySensorResource("HumiditySensor-A1")

    try:
        while True:
            humidity_sensor.measure()
            humidity_sensor.publish(mqtt_client)
            time.sleep(5)
    except KeyboardInterrupt:
        print("Shutting down...")
        mqtt_client.disconnect()
