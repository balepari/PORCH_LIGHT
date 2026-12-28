"""Accesso a strip e reed."""

from machine import Pin
from neopixel import NeoPixel

import config
from logic import layout

# Tempi SK6812 in ns: T0H, T0L, T1H, T1L
SK6812_TIMING = (300, 900, 600, 600)


class Zone:
    def __init__(self, name, strip, first_led, pins):
        self.name = name
        self.strip = strip
        self.first_led = first_led
        self.pins = [Pin(p, Pin.IN, Pin.PULL_UP) for p in pins]

    def read_open(self):
        """Stato grezzo di ogni sensore: True = aperto."""
        open_value = 1 if config.CLOSED_WITH_MAGNET else 0
        return [p.value() == open_value for p in self.pins]

    def fill(self, color):
        """Prepara il colore; va poi inviato con strip.write()."""
        for i in range(self.first_led, self.first_led + config.LEDS_PER_ZONE):
            self.strip[i] = color


def setup():
    """Restituisce (zone attive, strip), con tutti i LED spenti."""
    placed, totals = layout(config.ZONES, config.LEDS_PER_ZONE)
    strips = {
        column: NeoPixel(Pin(config.DATA_PINS[column], Pin.OUT), count,
                         bpp=4, timing=SK6812_TIMING)
        for column, count in totals.items()
    }
    for strip in strips.values():
        strip.write()
    zones = [Zone(name, strips[column], start, pins)
             for name, column, pins, start in placed]
    return zones, list(strips.values())
