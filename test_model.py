from model.battery_sensor import BatterySensorDescriptor
from model.humidity_sensor import HumiditySensorDescriptor
from model.irrigation_history import IrrigationHistoryDescriptor
from model.rain_sensor import RainSensorDescriptor
from model.temperature_sensor import TemperatureSensorDescriptor
import json

def test_sensors():
    # Test Battery Sensor
    battery_sensor = BatterySensorDescriptor()
    battery_sensor.measure()
    print("Battery Sensor JSON:", json.dumps(battery_sensor.to_json(), indent=2))
    print("Battery Sensor SenML:", json.dumps(battery_sensor.to_senml(), indent=2))

    # Test Humidity Sensor
    humidity_sensor = HumiditySensorDescriptor()
    humidity_sensor.measure()
    print("Humidity Sensor JSON:", json.dumps(humidity_sensor.to_json(), indent=2))
    print("Humidity Sensor SenML:", json.dumps(humidity_sensor.to_senml(), indent=2))

    # Test Rain Sensor
    rain_sensor = RainSensorDescriptor()
    rain_sensor.measure()
    print("Rain Sensor JSON:", json.dumps(rain_sensor.to_json(), indent=2))
    print("Rain Sensor SenML:", json.dumps(rain_sensor.to_senml(), indent=2))

    # Test Temperature Sensor
    temperature_sensor = TemperatureSensorDescriptor()
    temperature_sensor.measure()
    print("Temperature Sensor JSON:", json.dumps(temperature_sensor.to_json(), indent=2))
    print("Temperature Sensor SenML:", json.dumps(temperature_sensor.to_senml(), indent=2))

def test_irrigation_history():
    # Test Irrigation History Descriptor
    history = IrrigationHistoryDescriptor()
    history.increase_low_watering()
    history.increase_medium_watering()
    history.increase_high_watering()
    print("Irrigation History JSON:", history.to_json())
    print("Irrigation History SenML:", json.dumps(history.to_senml(), indent=2))

if __name__ == "__main__":
    print("Testing sensors...")
    test_sensors()
    print("\nTesting irrigation history...")
    test_irrigation_history()
