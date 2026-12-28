"""Collaudo: accende le zone una alla volta, poi mostra i sensori. Ctrl-C per uscire."""

import time

import config
from hardware import setup

zones, strips = setup()

for zone in zones:
    print("LED:", zone.name)
    for color in ((60, 0, 0, 0), (0, 60, 0, 0), (0, 0, 60, 0), config.COLOR, (0, 0, 0, 0)):
        zone.fill(color)
        zone.strip.write()
        time.sleep_ms(600)

print("Sensori: apri e chiudi le ante")
previous = None
while True:
    state = [zone.read_open() for zone in zones]
    if state != previous:
        previous = state
        for zone, values in zip(zones, state):
            print(zone.name, ["aperto" if v else "chiuso" for v in values])
        print("-")
    time.sleep_ms(50)
