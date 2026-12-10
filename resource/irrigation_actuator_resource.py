import json
import time
import paho.mqtt.client as mqtt

class IrrigationActuatorResource:
    def __init__(self, name, mqtt_topic="iot/actuator/irrigation"):
        self.name = name
        self.mqtt_topic = mqtt_topic
        self.command = None
        self.flow_rate = None  # Nuovo attributo per il flusso
        self.duration = None   # Nuovo attributo per la durata

    def process_command(self, command_payload):
        try:
            command = json.loads(command_payload)
            self.command = command

            # Estrai flow_rate e duration dal comando, se presenti
            self.flow_rate = command.get("flow_rate")
            self.duration = command.get("duration")

            print(f"{self.name} processed command: {command}")
        except json.JSONDecodeError as e:
            print(f"Error decoding command payload: {e}")

    def to_json(self):
        # Includi flow_rate e duration nel JSON
        return {
            "actuator_name": self.name,
            "command": self.command,
            "flow_rate": self.flow_rate,
            "duration": self.duration,
            "timestamp": int(time.time())
        }

    def publish_status(self, mqtt_client):
        # Pubblica lo stato dell'attuatore, incluso flow_rate e duration
        if self.command:
            payload_json = json.dumps(self.to_json())
            mqtt_client.publish(self.mqtt_topic, payload_json)
            print(f"Published actuator status to {self.mqtt_topic}: {payload_json}")
