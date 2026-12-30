<div align="center">

<img src="docs/assets/banner.svg" alt="AquaBot — IoT smart irrigation over MQTT" width="100%"/>

<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/> <img src="https://img.shields.io/badge/MQTT-660066?style=for-the-badge&logo=mqtt&logoColor=white" alt="MQTT"/> <img src="https://img.shields.io/badge/paho--mqtt-3C5280?style=for-the-badge&logo=eclipse&logoColor=white" alt="paho-mqtt"/> <img src="https://img.shields.io/badge/SenML%20RFC%208428-0A84FF?style=for-the-badge" alt="SenML RFC 8428"/> <img src="https://img.shields.io/badge/IoT-0891b2?style=for-the-badge" alt="IoT"/>

<a href="#architecture"><b>Architecture</b></a> · <a href="#irrigation-logic"><b>Irrigation logic</b></a> · <a href="#run-it"><b>Run it</b></a> · <a href="#project-structure"><b>Project structure</b></a>

</div>

A simulated smart-irrigation system: field sensors publish readings over **MQTT**, a data center
decides how much to water, and an irrigation actuator applies the command and logs water consumption.
Messages use **JSON** and **SenML** (RFC 8428), the IETF format for sensor measurements.

<p align="center">
  <img src="docs/assets/terminal.svg" width="100%" alt="Sensors publishing SenML over MQTT, data center processing, actuator receiving the command"/>
  <br/><sub>Real run against a local Mosquitto broker (output shortened, values rounded)</sub>
</p>

## Architecture

```mermaid
flowchart LR
    subgraph Field["Field (simulated)"]
        T[🌡️ Temperature]
        H[💧 Humidity]
        R[🌧️ Rain]
        B[🔋 Battery]
    end

    Broker(((MQTT broker<br/>localhost:1883)))
    DC[🧠 Data center<br/>data_processor.py]
    Act[🚿 Irrigation actuator /<br/>water usage logger]
    Mon[📟 Sensor monitor]

    T & H & R & B -- "iot/sensor/*" --> Broker
    Broker -- "iot/sensor/*" --> DC
    Broker -- "iot/sensor/*" --> Mon
    DC -- "iot/processed/data" --> Broker
    DC -- "iot/actuator/irrigation" --> Broker
    Broker -- "iot/actuator/irrigation" --> Act
```

### MQTT topics

| Topic | Publisher | Payload |
|---|---|---|
| `iot/sensor/temperature` | sensor publisher | °C, JSON + SenML |
| `iot/sensor/humidity` | sensor publisher | %, JSON + SenML |
| `iot/sensor/rain` | sensor publisher | mm, JSON + SenML |
| `iot/sensor/battery` | sensor publisher | %, JSON + SenML |
| `iot/processed/data` | data center | SenML pack of the latest readings |
| `iot/actuator/irrigation` | data center | SenML irrigation command (level, flow rate, duration) |

## Irrigation logic

The data center waits until every sensor has reported, sends one command, then waits for new readings
from all of them. If a sensor goes silent, no further command is sent.

Each reading sets the highest level it allows, and the lowest of the three wins:

| Level | Temperature | Humidity | Rain | Flow rate | Duration | Water |
|---|---|---|---|---:|---:|---:|
| NONE | < 20 °C | > 70 % | > 50 mm | 0 | 0 | 0 |
| **LOW** | 20–40 °C | 50–70 % | 30–50 mm | 5 L/s | 60 s | 300 L |
| **MEDIUM** | 40–50 °C | 30–50 % | 10–30 mm | 10 L/s | 120 s | 1 200 L |
| **HIGH** | > 50 °C | < 30 % | < 10 mm | 15 L/s | 180 s | 2 700 L |

For example, 45 °C with 15 % humidity and no rain gives MEDIUM: air and rain would allow HIGH, the
temperature stops at MEDIUM. Every combination has an answer, and hotter, drier or less rainy
conditions never get less water. The thresholds are illustrative, not agronomic advice.

The water usage subscriber computes `flow rate × duration` for every command and appends it to
`water_consumption_log.txt`.

### Example irrigation command (SenML)

```json
[
  {"n": "low_irrigation", "v": 1},
  {"n": "medium_irrigation", "v": 0},
  {"n": "high_irrigation", "v": 0},
  {"n": "total_irrigation", "v": 1, "bu": "count", "bn": "irrigator-A1"},
  {"n": "flow_rate", "v": 5, "u": "L/s", "bn": "irrigator-A1"},
  {"n": "duration", "v": 60, "u": "s", "bn": "irrigator-A1"}
]
```

## Run it

**Requirements:** Python 3.10+ and an MQTT broker on `localhost:1883`
(for example [Eclipse Mosquitto](https://mosquitto.org/download/)).

```bash
git clone https://github.com/Yaselam97/AquaBot.git
cd AquaBot
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

mosquitto -p 1883                                   # 1. broker
```

Then, each in its own terminal from the project folder:

```bash
python datacenter/data_processor.py                 # 2. decision logic
python client/water_usage_subscriber.py             # 3. actuator + water log
python client/sensor_data_subscriber.py             # 4. (optional) live sensor monitor
python client/sensor_data_publisher.py              # 5. sensors, a reading every 5 s
```

Quick checks without a broker:

```bash
python test_model.py                                # sensor models
python -m unittest test_irrigation                  # irrigation decision
```

## Project structure

```
├── model/             # sensor descriptors: measure(), to_json(), to_senml(); irrigation history
├── resource/          # MQTT resources: sensors that publish, irrigation actuator
├── request/           # irrigation request descriptor
├── client/            # sensor publisher, sensor monitor, water usage subscriber
├── datacenter/        # data_processor.py: aggregation and irrigation decision
├── test_model.py      # prints JSON and SenML for every model
└── test_irrigation.py # irrigation decision and sensor readings
```

## Next steps

- Read broker host and port from environment variables instead of constants
- Replace the random sensor values with real hardware (ESP32, DHT22, rain gauge)
- Store readings in a time-series database and add a dashboard

## Author

**Yassine El Amrati** — [GitHub](https://github.com/Yaselam97) · [LinkedIn](https://www.linkedin.com/in/yassine-el-amrati/)
