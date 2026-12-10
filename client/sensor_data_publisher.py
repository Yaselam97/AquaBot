import sys
import os

# Aggiunge il percorso della directory principale del progetto
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import paho.mqtt.client as mqtt
import time
import json
from model.temperature_sensor import TemperatureSensorDescriptor
from model.humidity_sensor import HumiditySensorDescriptor
from model.rain_sensor import RainSensorDescriptor
from model.battery_sensor import BatterySensorDescriptor


BROKER = "localhost"
PORT = 1883

# MQTT Topics
TOPIC_TEMPERATURE = "iot/sensor/temperature"
TOPIC_HUMIDITY = "iot/sensor/humidity"
TOPIC_RAIN = "iot/sensor/rain"
TOPIC_BATTERY = "iot/sensor/battery"

def publish_sensor_data(client, sensor, topic):
    sensor.measure()
    payload_json = json.dumps(sensor.to_json())
    payload_senml = json.dumps(sensor.to_senml())

    # Publish JSON and SenML
    client.publish(topic, payload_json)
    print(f"Published JSON to {topic}: {payload_json}")

    client.publish(topic, payload_senml)
    print(f"Published SenML to {topic}: {payload_senml}")

# MQTT Callbacks
def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT Broker with code {rc}")

def main():
    client = mqtt.Client()
    client.on_connect = on_connect
    client.connect(BROKER, PORT, 60)
    client.loop_start()

    # Initialize sensors
    temperature_sensor = TemperatureSensorDescriptor()
    humidity_sensor = HumiditySensorDescriptor()
    rain_sensor = RainSensorDescriptor()
    battery_sensor = BatterySensorDescriptor()

    try:
        while True:
            publish_sensor_data(client, temperature_sensor, TOPIC_TEMPERATURE)
            publish_sensor_data(client, humidity_sensor, TOPIC_HUMIDITY)
            publish_sensor_data(client, rain_sensor, TOPIC_RAIN)
            publish_sensor_data(client, battery_sensor, TOPIC_BATTERY)
            time.sleep(5)
    except KeyboardInterrupt:
        print("Shutting down...")
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    main()