import paho.mqtt.client as mqtt
import json

BROKER = "localhost"
PORT = 1883

# MQTT Topics
TOPIC_TEMPERATURE = "iot/sensor/temperature"
TOPIC_HUMIDITY = "iot/sensor/humidity"
TOPIC_RAIN = "iot/sensor/rain"
TOPIC_BATTERY = "iot/sensor/battery"

# MQTT Callbacks
def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT Broker with code {rc}")
    client.subscribe([(TOPIC_TEMPERATURE, 0), (TOPIC_HUMIDITY, 0), (TOPIC_RAIN, 0), (TOPIC_BATTERY, 0)])

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        print(f"Received message on {msg.topic}: {payload}")
    except json.JSONDecodeError as e:
        print(f"Error decoding message: {e}")

def main():
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER, PORT, 60)

    try:
        client.loop_forever()
    except KeyboardInterrupt:
        print("Shutting down...")
        client.disconnect()

if __name__ == "__main__":
    main()