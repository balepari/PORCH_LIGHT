# PORCH_LIGHT
Shelf boxes lighting system

Illumina il cubicolo Kallax di cui si apre l'anta. Waveshare RP2040-Zero,
strip SK6812 RGBCW (6000-6500K) e un reed per anta. Funziona senza rete.

## Disposizione e pin

| Colonna sinistra (dati GP14) | Reed | Colonna destra (dati GP15) | Reed |
|---|---|---|---|
| | | DX1 anta | GP2 |
| SX1 anta | GP0 | DX2 anta | GP3 |
| SX2 cassetti (opzionale) | GP5, GP6 | DX3 cassetti (opzionale) | GP7, GP8 |
| SX3 anta | GP1 | DX4 anta | GP4 |

## Collegamenti

Schema completo: [PDF](hardware/porch_light.pdf), progetto KiCad 10 in
`hardware/porch_light.kicad_pro`.

- **Reed:** un filo al GPIO, l'altro a GND. Il pull-up e' interno.
- **74AHCT125:** pin 14 a 5 V, pin 7 a GND, 100 nF tra i due.
  - Colonna SX: GP14 -> pin 2, pin 3 -> 330 ohm -> DIN della prima strip. Pin 1 a GND.
  - Colonna DX: GP15 -> pin 5, pin 6 -> 330 ohm -> DIN della prima strip. Pin 4 a GND.
  - Canali non usati: pin 9, 10, 12 e 13 a GND.
- **Catena dati:** dall'alto in basso, DOUT di una strip -> DIN della successiva.
- **Alimentazione:** 5 V e GND in parallelo a ogni strip, un fusibile da 2 A per
  colonna, 1000 uF sull'ingresso. GND in comune con l'RP2040-Zero.

> **Non collegare insieme USB e alimentatore al pin 5V della scheda.** Per
> programmarla scollega il filo dei 5 V dalla scheda e lascia collegato GND.

## Installazione

1. Installa MicroPython per RP2040: tieni premuto BOOT, collega l'USB e copia il
   file `.uf2` sul disco che compare.
2. Dal PC:

```
pip install mpremote
cd firmware
mpremote cp config.py logic.py hardware.py :
mpremote run collaudo.py
mpremote cp main.py :
mpremote reset
```

Le impostazioni (colore, dissolvenze, spegnimento automatico, cassetti) sono in
`firmware/config.py`.

## Test su PC

```
python -m unittest discover tests
```
