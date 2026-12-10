import paho.mqtt.client as mqtt
import json

BROKER = "localhost"
PORT = 1883

TOPIC_IRRIGATION = "iot/actuator/irrigation"

# MQTT Callbacks
def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT Broker with code {rc}")
    client.subscribe(TOPIC_IRRIGATION)

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        print(f"Irrigation Command Received: {payload}")

        # Verifica se il payload è una lista
        if isinstance(payload, list):
            # Controlla se il payload contiene `flow_rate` e `duration`
            flow_rate = None
            duration = None

            for item in payload:
                if item.get("n") == "flow_rate":
                    flow_rate = item.get("v", 0)
                elif item.get("n") == "duration":
                    duration = item.get("v", 0)

            # Calcola il consumo d'acqua se flow_rate e duration sono presenti
            if flow_rate is not None and duration is not None:
                water_consumption = flow_rate * duration
                print(f"Water Consumption: {water_consumption} liters")

                # Log dei dati
                with open("water_consumption_log.txt", "a") as log_file:
                    log_file.write(
                        f"Flow Rate: {flow_rate} L/s, Duration: {duration} s, Consumption: {water_consumption} L\n"
                    )
            else:
                # Messaggi senza `flow_rate` o `duration` vengono ignorati
                print("Message does not contain flow_rate or duration, skipping.")
        else:
            print("Payload is not a list, skipping.")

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
