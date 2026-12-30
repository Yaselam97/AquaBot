import contextlib
import io
import json
import types
import unittest

from datacenter import data_processor as dc


def level(temperature, humidity, rain):
    return dc.irrigation_level(temperature, humidity, rain)[0]


def send(*rounds):
    """Sends rounds of SenML readings to the data center and returns the irrigation commands it publishes."""
    published = []
    client = types.SimpleNamespace(publish=lambda topic, payload: published.append((topic, json.loads(payload))))
    dc.sensor_data.update(dict.fromkeys(dc.sensor_data))
    with contextlib.redirect_stdout(io.StringIO()):
        for readings in rounds:
            for name, value in readings.items():
                message = {"n": name, "v": value}
                dc.on_message(client, None, types.SimpleNamespace(
                    topic=f"iot/sensor/{name}", payload=json.dumps(message).encode()))
    return [{item["n"]: item["v"] for item in payload} for topic, payload in published if topic == dc.TOPIC_IRRIGATION]


class IrrigationLevel(unittest.TestCase):

    def test_hot_dry_and_no_rain_is_watered(self):
        self.assertEqual(level(35, 20, 0), "LOW")
        self.assertEqual(level(45, 15, 0), "MEDIUM")
        self.assertEqual(level(55, 15, 0), "HIGH")

    def test_one_reading_is_enough_to_stop_the_water(self):
        self.assertEqual(level(19, 15, 0), "NONE")
        self.assertEqual(level(45, 71, 0), "NONE")
        self.assertEqual(level(45, 15, 51), "NONE")

    def test_limits_of_each_level(self):
        self.assertEqual([level(t, 0, 0) for t in (19.9, 20, 40, 40.1, 50, 50.1)],
                         ["NONE", "LOW", "LOW", "MEDIUM", "MEDIUM", "HIGH"])
        self.assertEqual([level(60, h, 0) for h in (29.9, 30, 49.9, 50, 70, 70.1)],
                         ["HIGH", "MEDIUM", "MEDIUM", "LOW", "LOW", "NONE"])
        self.assertEqual([level(60, 0, r) for r in (9.9, 10, 29.9, 30, 50, 50.1)],
                         ["HIGH", "MEDIUM", "MEDIUM", "LOW", "LOW", "NONE"])

    def test_worse_conditions_never_get_less_water(self):
        def water(t, h, r):
            _, flow_rate, duration = dc.irrigation_level(t, h, r)
            return flow_rate * duration

        for t in range(0, 61, 5):
            for h in range(0, 101, 5):
                for r in range(0, 101, 5):
                    self.assertGreaterEqual(water(t + 5, h, r), water(t, h, r))
                    self.assertLessEqual(water(t, h + 5, r), water(t, h, r))
                    self.assertLessEqual(water(t, h, r + 5), water(t, h, r))

    def test_a_broken_reading_does_not_open_the_water(self):
        nan = float("nan")
        for readings in ((nan, 10, 0), (55, nan, 0), (55, 10, nan)):
            self.assertEqual(level(*readings), "NONE")


HOT_AND_DRY = dict(temperature=45, humidity=15, rain=0, battery=80)
RAINY = dict(temperature=45, humidity=15, rain=60, battery=80)


class SensorReadings(unittest.TestCase):

    def test_zero_is_a_reading(self):
        commands = send(HOT_AND_DRY)
        self.assertEqual(len(commands), 1)
        self.assertEqual((commands[0]["medium_irrigation"], commands[0]["flow_rate"], commands[0]["duration"]),
                         (1, 10, 120))

    def test_no_command_until_every_sensor_has_reported(self):
        self.assertEqual(send(dict(temperature=45, humidity=15, rain=0)), [])

    def test_one_command_for_each_round_of_readings(self):
        commands = send(HOT_AND_DRY, RAINY, HOT_AND_DRY)
        self.assertEqual([c["flow_rate"] * c["duration"] for c in commands], [1200, 0, 1200])

    def test_a_silent_sensor_stops_the_next_command(self):
        without_rain = {name: value for name, value in HOT_AND_DRY.items() if name != "rain"}
        self.assertEqual(len(send(HOT_AND_DRY, without_rain, without_rain)), 1)


if __name__ == "__main__":
    unittest.main()
