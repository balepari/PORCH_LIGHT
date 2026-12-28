"""PORCH_LIGHT: accende il cubicolo quando si apre la sua anta."""

import time

import config
from hardware import setup
from logic import Fader, Sensor, scale

LOOP_MS = 10
REFRESH_MS = 1000  # reinvio periodico: corregge eventuali disturbi sui LED


def run():
    zones, strips = setup()
    sensors = [[Sensor(config.DEBOUNCE_MS, config.AUTO_OFF_MS) for _ in z.pins]
               for z in zones]
    faders = [Fader(config.FADE_IN_MS, config.FADE_OUT_MS) for _ in zones]
    colors = [(0, 0, 0, 0)] * len(zones)
    was_on = [False] * len(zones)

    wdt = None
    if config.WATCHDOG:
        from machine import WDT
        wdt = WDT(timeout=5000)

    last = last_refresh = time.ticks_ms()
    while True:
        now = time.ticks_ms()
        dt = time.ticks_diff(now, last)
        last = now

        refresh = time.ticks_diff(now, last_refresh) >= REFRESH_MS
        if refresh:
            last_refresh = now

        for i, zone in enumerate(zones):
            on = False
            for sensor, raw in zip(sensors[i], zone.read_open()):
                if sensor.update(raw, now):
                    on = True
            if on != was_on[i]:
                was_on[i] = on
                print(zone.name, "accesa" if on else "spenta")

            color = scale(config.COLOR, faders[i].update(on, dt))
            if color != colors[i]:
                colors[i] = color
                zone.fill(color)
                refresh = True

        if refresh:
            for strip in strips:
                strip.write()

        if wdt:
            wdt.feed()
        time.sleep_ms(LOOP_MS)


if __name__ == "__main__":
    run()
