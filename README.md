# PORCH_LIGHT
Shelf boxes lighting system

Illumina il cubicolo Kallax di cui si apre l'anta. Waveshare RP2040-Zero,
strip SK6812 RGBCW (6000-6500K) e un reed per anta. Funziona senza Wi-Fi.

**Variante 230 V:** l'alimentatore e' sulla scheda, che si collega direttamente
alla rete elettrica.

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
  colonna, 1000 uF all'uscita dell'alimentatore. GND in comune con l'RP2040-Zero.

> **USB solo con la spina 230 V staccata e il ponticello JP3 tolto.** Rimetti JP3
> prima di ridare corrente.

## Sicurezza 230 V

**Pericolo di morte: la zona in basso a destra della scheda e' a tensione di rete.**

- Apri la scatola solo a spina staccata. Mai alimentare la scheda fuori dalla scatola.
- Scatola chiusa in plastica autoestinguente (V-0), con fermacavo. Lascia 10 mm
  liberi attorno all'alimentatore e almeno 5 mm sotto la scheda, con un foglio isolante.
- Distanziali e viti in nylon, almeno vicino alla zona di rete.
- Cavo a doppio isolamento 2x0,75 mm2 con spina, senza terra (Classe II). Fase e
  neutro sui morsetti L e N di J7.
- F3 e' un T1A ad alto potere di interruzione (T1AH250V, ceramico): non sostituirlo
  con un valore maggiore.
- Prima accensione: fatti controllare la scheda da un elettricista o da un tecnico
  qualificato, e misura i 5 V senza strip collegate.

L'alimentatore e' certificato, la scheda completa no.

## PCB

![PCB](hardware/porch_light_pcb.png)

100 x 118 mm, 2 strati, 6 fori M3. File per la produzione:
`hardware/porch_light_gerber.zip`.

I componenti a bassa tensione sono SMD. Quelli di rete (U3, F3, J7) sono passanti,
per tenuta meccanica.

| Rif. | Componente |
|---|---|
| U1 | RP2040-Zero, saldato di piatto dai castellati, USB verso il bordo |
| U2 | 74AHCT125 SOIC-14 (3,9 mm) |
| F1, F2 | portafusibile SMD 5x20 Schurter OGN-SMD, fusibile T2A |
| U3 | Mean Well IRM-30-5, 5 V 6 A (versione da circuito stampato, non ST) |
| F3 | portafusibile chiuso 5x20 Schurter FPG4 con cappuccio, fusibile T1AH250V |
| J7 | morsetto a vite CamdenBoss CTB0202/2, passo 10 mm: ingresso 230 V~. Identici: RS PRO 897-0963, RND 205-00078 |
| J2, J3 | Phoenix PTSM 0,5/3-2,5-V SMD (1771101): strip SX e DX |
| J4 | Phoenix PTSM 0,5/8-2,5-V SMD: reed SX1, SX2A, SX2B, SX3 |
| J5 | Phoenix PTSM 0,5/4-2,5-V SMD: reed DX1, DX2 |
| J6 | Phoenix PTSM 0,5/6-2,5-V SMD: reed DX3A, DX3B, DX4 |
| JP3 | pin header SMD 1x2 verticale, passo 2,54 mm (pin 1 a sinistra), con ponticello |
| C1 | elettrolitico SMD 1000 uF 10 V, 10x10,5 mm |
| C2 | 100 nF 0805 |
| R1, R2 | 330 ohm 1206 |

I morsetti PTSM sono a molla, filo dall'alto, massimo 0,5 mm2 e 6 A. Non usare
la variante "HV", che ha un'impronta diversa.

Le distanze della rete (8 mm verso la bassa tensione, 2,5 mm tra L e N) sono regole
DRC in `hardware/porch_light.kicad_dru`. `controlla_230v.py` le verifica a parte.

### Rigenerare schema e PCB

Schema, footprint e PCB sono generati dagli script in `hardware/tools/`. Serve
KiCad 10 su Windows; da Git Bash:

```
bash hardware/tools/genera.sh
```

Il risultato, con i rapporti ERC e DRC, va in `hardware/tools/out/`. I file in
`hardware/` non vengono toccati: le modifiche fatte a mano in KiCad non passano
agli script.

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
