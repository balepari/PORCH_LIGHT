"""Configurazione: normalmente e' l'unico file da modificare."""

# Colore (R, G, B, W), 0-255. Il bianco usa solo il LED W dedicato (6000-6500K).
COLOR = (0, 0, 0, 255)

LEDS_PER_ZONE = 18        # 30 cm a 60 LED/m
FADE_IN_MS = 300
FADE_OUT_MS = 800
DEBOUNCE_MS = 30
AUTO_OFF_MS = 10 * 60 * 1000  # spegne un'anta dimenticata aperta (o filo rotto)

# True: contatto CHIUSO con il magnete vicino (consigliato).
# False: contatto aperto con il magnete vicino.
CLOSED_WITH_MAGNET = True

# Da attivare a installazione finita: riavvia la scheda se il programma si blocca.
WATCHDOG = False

# Pin dati di ogni colonna (verso il 74AHCT125).
DATA_PINS = {"SX": 14, "DX": 15}

# (nome, colonna, pin dei sensori, attiva)
# In ogni colonna l'ordine e' quello della catena dati, partendo dal controller.
# Una zona non attiva non occupa LED nella catena.
ZONES = (
    ("SX1 anta alta", "SX", (0,), True),
    ("SX2 cassetti", "SX", (5, 6), False),
    ("SX3 anta bassa", "SX", (1,), True),
    ("DX1 anta alta", "DX", (2,), True),
    ("DX2 anta", "DX", (3,), True),
    ("DX3 cassetti", "DX", (7, 8), False),
    ("DX4 anta bassa", "DX", (4,), True),
)
