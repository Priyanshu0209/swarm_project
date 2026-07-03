import math, time
from config import FORMATION_SPACING as S

# 2 followers only — all formations adjusted for 3-drone system
FORMATIONS = {
    "diamond": [(S, 0, 0), (-S, 0, 0)],
    "v":       [(S*0.8, S, 0), (S*0.8, -S, 0)],
    "line":    [(0, S, 0), (0, -S, 0)],
    "square":  [(S, S, 0), (S, -S, 0)],
    "circle":  [(S, 0, 0), (-S, 0, 0)],
    "arrow":   [(S, 0, 0), (S*0.5, S, 0)],
    "expand":  [], "contract": [], "rotate": [],
}

class FormationManager:
    def __init__(self):
        self.current = "diamond"
        self.spacing = S
        self._rotate_angle = 0.0
        self._last_rotate_time = time.time()

    def get_offsets(self, num_followers=2):
        if self.current == "expand":
            self.spacing = min(self.spacing + 0.5, 20.0)
            self.current = "diamond"
        elif self.current == "contract":
            self.spacing = max(self.spacing - 0.5, 1.5)
            self.current = "diamond"
        if self.current == "rotate":
            return self._rotating_offsets(num_followers)
        offsets = FORMATIONS.get(self.current, FORMATIONS["diamond"])
        scale = self.spacing / S
        return [(n*scale, e*scale, d) for n, e, d in offsets][:num_followers]

    def _rotating_offsets(self, num_followers):
        now = time.time()
        dt = now - self._last_rotate_time
        self._last_rotate_time = now
        self._rotate_angle = (self._rotate_angle + dt * 30.0) % 360
        offsets = []
        for i in range(num_followers):
            rad = math.radians((360.0/num_followers)*i + self._rotate_angle)
            offsets.append((self.spacing*math.cos(rad), self.spacing*math.sin(rad), 0.0))
        return offsets

    def set_formation(self, name):
        self.current = name
        print(f"[Formation] Switched to: {name.upper()}")

    def get_name(self):
        return self.current.upper()
