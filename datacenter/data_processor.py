import paho.mqtt.client as mqtt
import json
import time

BROKER = "localhost"
PORT = 1883

# MQTT Topics
TOPIC_SENSORS = ["iot/sensor/temperature", "iot/sensor/humidity", "iot/sensor/rain", "iot/sensor/battery"]
TOPIC_IRRIGATION = "iot/actuator/irrigation"
TOPIC_PROCESSED = "iot/processed/data"

# Stato corrente dei sensori
sensor_data = {
    "temperature": None,
    "humidity": None,
    "rain": None,
    "battery": None
}

# Livelli di irrigazione: nome, portata (L/s), durata (s)
LEVELS = [("NONE", 0, 0), ("LOW", 5, 60), ("MEDIUM", 10, 120), ("HIGH", 15, 180)]

def irrigation_level(temperature, humidity, rain):
    """Ogni lettura indica il livello massimo che permette: vale il più basso dei tre.

    Così ogni combinazione ha una risposta, e più caldo, aria più secca
    o meno pioggia non riducono mai l'acqua.
    """
    by_temperature = 3 if temperature > 50 else 2 if temperature > 40 else 1 if temperature >= 20 else 0
    by_humidity = 3 if humidity < 30 else 2 if humidity < 50 else 1 if humidity <= 70 else 0
    by_rain = 3 if rain < 10 else 2 if rain < 30 else 1 if rain <= 50 else 0
    return LEVELS[min(by_temperature, by_humidity, by_rain)]

def process_data():
    temperature = sensor_data["temperature"]
    humidity = sensor_data["humidity"]
    rain = sensor_data["rain"]
    battery = sensor_data["battery"]

    if None in (temperature, humidity, rain, battery):
        print("Dati incompleti, in attesa di tutti i sensori...")
        return None, None

    print(f"Processed temperature: {temperature}")
    print(f"Processed humidity: {humidity}")
    print(f"Processed rain: {rain}")
    print(f"Processed battery: {battery}")

    level, flow_rate, duration = irrigation_level(temperature, humidity, rain)
    if level == "NONE":
        print(f"Nessuna condizione soddisfatta: temperature={temperature}, humidity={humidity}, rain={rain}")


    output_senml = [
        {"n": "temperature", "v": temperature, "t": int(time.time()), "u": "°C", "bn": "irrigator-A1"},
        {"n": "humidity", "v": humidity, "t": int(time.time()), "u": "%", "bn": "irrigator-A1"},
        {"n": "rain", "v": rain, "t": int(time.time()), "u": "mm", "bn": "irrigator-A1"},
        {"n": "battery", "v": battery, "t": int(time.time()), "u": "%", "bn": "irrigator-A1"}
        
    ]

    irrigation_senml = [
        {"n": "low_irrigation", "v": 1 if level == "LOW" else 0},
        {"n": "medium_irrigation", "v": 1 if level == "MEDIUM" else 0},
        {"n": "high_irrigation", "v": 1 if level == "HIGH" else 0},
        {"n": "total_irrigation", "v": 1 if level != "NONE" else 0, "bu": "count", "bt": int(time.time()), "bn": "irrigator-A1"},
        {"n": "flow_rate", "v": flow_rate, "u": "L/s", "t": int(time.time()), "bn": "irrigator-A1"},
        {"n": "duration", "v": duration, "u": "s", "t": int(time.time()), "bn": "irrigator-A1"}
        ]

    return output_senml, irrigation_senml



def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()  # Decodifica il payload grezzo
        print(f"Raw payload: {payload}")

        # Tenta di trasformare il payload in un dizionario Python
        if isinstance(payload, str):
            try:
                payload = json.loads(payload)
            except json.JSONDecodeError as e:
                print(f"Error decoding JSON: {e}")
                return

        # Verifica che il payload sia un dizionario
        if not isinstance(payload, dict):
            print(f"Invalid payload format: {payload}")
            return

        # Estrai il tipo di sensore dal topic MQTT
        sensor_type = msg.topic.split("/")[-1]
        if sensor_type in sensor_data:
            # Estrarre il valore corretto in base al formato del payload (0 è una lettura valida)
            sensor_data[sensor_type] = payload.get("v", payload.get("value"))
            print(f"Updated sensor data: {sensor_data}")

        # Processa i dati solo quando tutti i sensori hanno inviato valori
        sensor_data_senml, irrigation_senml = process_data()

        if sensor_data_senml and irrigation_senml:
            client.publish(TOPIC_PROCESSED, json.dumps(sensor_data_senml))
            print("Published sensor data SenML:")
            print(json.dumps(sensor_data_senml, indent=4))

            client.publish(TOPIC_IRRIGATION, json.dumps(irrigation_senml))
            print("Published irrigation command in JSON format:")
            print(json.dumps(irrigation_senml, indent=4))

            # Un solo comando per giro: per il prossimo servono letture nuove da tutti i sensori
            sensor_data.update(dict.fromkeys(sensor_data))

    except Exception as e:
        print(f"Unexpected error: {e}")


def main():
    client = mqtt.Client()
    client.on_connect = lambda c, u, f, rc: c.subscribe([(topic, 0) for topic in TOPIC_SENSORS])
    client.on_message = on_message
    client.connect(BROKER, PORT, 60)

    try:
        client.loop_forever()
    except KeyboardInterrupt:
        print("Shutting down...")
        client.disconnect()

if __name__ == "__main__":
    main()
