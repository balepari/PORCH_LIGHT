"""Test su PC, con hardware simulato: python -m unittest discover tests"""

import pathlib
import sys
import time
import types
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "firmware"))

clock = [0]
levels = {}
strips = {}


class Stop(Exception):
    pass


class Pin:
    IN, OUT, PULL_UP = 0, 1, 2

    def __init__(self, n, mode, pull=None):
        self.n = n

    def value(self):
        return levels.get(self.n, 0)  # 0 = contatto chiuso


class NeoPixel:
    def __init__(self, pin, n, bpp=3, timing=1):
        assert bpp == 4
        self.buf = [(0, 0, 0, 0)] * n
        self.sent = None
        strips[pin.n] = self

    def __setitem__(self, i, color):
        self.buf[i] = color

    def write(self):
        self.sent = list(self.buf)


sys.modules["machine"] = types.SimpleNamespace(Pin=Pin)
sys.modules["neopixel"] = types.SimpleNamespace(NeoPixel=NeoPixel)
time.ticks_ms = lambda: clock[0]
time.ticks_diff = lambda a, b: a - b

import config  # noqa: E402
import main  # noqa: E402
from logic import Sensor, layout  # noqa: E402

OFF, WHITE = (0, 0, 0, 0), (0, 0, 0, 255)


def simulate(events, end):
    """events: {ms: (pin, livello)}. Esegue main.run() fino a end."""
    clock[0] = 0
    levels.clear()
    strips.clear()

    def sleep_ms(ms):
        clock[0] += ms
        if clock[0] in events:
            pin, value = events[clock[0]]
            levels[pin] = value
        if clock[0] >= end:
            raise Stop

    time.sleep_ms = sleep_ms
    try:
        main.run()
    except Stop:
        pass


class FirmwareTest(unittest.TestCase):
    def test_only_the_open_zone_lights(self):
        simulate({100: (1, 1)}, 1000)  # SX3: secondo segmento della colonna SX
        self.assertEqual(strips[14].sent, [OFF] * 18 + [WHITE] * 18)
        self.assertEqual(strips[15].sent, [OFF] * 54)

    def test_closing_turns_off(self):
        simulate({100: (4, 1), 1000: (4, 0)}, 3000)
        self.assertEqual(strips[15].sent, [OFF] * 54)

    def test_auto_off(self):
        simulate({100: (0, 1)}, config.AUTO_OFF_MS + 2000)
        self.assertEqual(strips[14].sent, [OFF] * 36)

    def test_auto_off_rearms_after_closing(self):
        s = Sensor(30, 1000)
        s.update(True, 0)
        self.assertTrue(s.update(True, 30))
        self.assertFalse(s.update(True, 1030))
        s.update(False, 1100)
        s.update(False, 1130)
        s.update(True, 1200)
        self.assertTrue(s.update(True, 1230))

    def test_bounce_is_ignored(self):
        s = Sensor(30, 1000)
        for now in range(0, 200, 10):
            self.assertFalse(s.update(now % 20 == 0, now))

    def test_enabling_drawers_shifts_the_chain(self):
        zones = [(n, c, p, True) for n, c, p, _ in config.ZONES]
        placed, totals = layout(zones, 18)
        self.assertEqual(totals, {"SX": 54, "DX": 72})
        self.assertEqual([z[3] for z in placed], [0, 18, 36, 0, 18, 36, 54])

    def test_pins_are_unique(self):
        pins = [p for z in config.ZONES for p in z[2]] + list(config.DATA_PINS.values())
        self.assertEqual(len(pins), len(set(pins)))


if __name__ == "__main__":
    unittest.main()
