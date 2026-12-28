"""Logica senza hardware, provabile anche sul PC."""

try:
    from time import ticks_diff
except ImportError:  # Python su PC
    def ticks_diff(a, b):
        return a - b


class Sensor:
    """Antirimbalzo e spegnimento automatico di un'anta o di un cassetto."""

    def __init__(self, debounce_ms, auto_off_ms):
        self.debounce_ms = debounce_ms
        self.auto_off_ms = auto_off_ms
        self.is_open = False
        self.expired = False
        self._changing_since = None
        self._opened_at = 0

    def update(self, raw_open, now):
        """Aggiorna lo stato; restituisce True se la luce va tenuta accesa."""
        if raw_open == self.is_open:
            self._changing_since = None
        elif self._changing_since is None:
            self._changing_since = now
        elif ticks_diff(now, self._changing_since) >= self.debounce_ms:
            self.is_open = raw_open
            self.expired = False
            self._changing_since = None
            self._opened_at = now

        if self.is_open and ticks_diff(now, self._opened_at) >= self.auto_off_ms:
            self.expired = True  # si riarma solo richiudendo
        return self.is_open and not self.expired


class Fader:
    """Dissolvenza lineare nel tempo tra 0.0 e 1.0."""

    def __init__(self, in_ms, out_ms):
        self.in_ms = in_ms
        self.out_ms = out_ms
        self.level = 0.0

    def update(self, on, dt_ms):
        if on:
            self.level = min(1.0, self.level + dt_ms / self.in_ms)
        else:
            self.level = max(0.0, self.level - dt_ms / self.out_ms)
        return self.level


def scale(color, level):
    """Applica il livello con curva quadratica, piu' naturale per l'occhio."""
    k = level * level
    return tuple(int(c * k + 0.5) for c in color)


def layout(zones, leds_per_zone):
    """Restituisce ([(nome, colonna, pin, primo_led)], {colonna: totale_led})."""
    placed = []
    totals = {}
    for name, column, pins, enabled in zones:
        if enabled:
            start = totals.get(column, 0)
            placed.append((name, column, pins, start))
            totals[column] = start + leds_per_zone
    return placed, totals
