import pygame
import random
import math

COLORS = [
    {"bg": (10, 24, 64),  "ring": (77, 159, 255),  "txt": (160, 208, 255)},
    {"bg": (26, 0,  48),  "ring": (204, 68, 255),   "txt": (224, 160, 255)},
    {"bg": (0,  26, 32),  "ring": (0,  255, 204),   "txt": (128, 255, 232)},
    {"bg": (26, 16, 0),   "ring": (255, 170, 0),    "txt": (255, 224, 144)},
    {"bg": (26, 0,  16),  "ring": (255, 68,  136),  "txt": (255, 170, 204)},
    {"bg": (0,  20, 18),  "ring": (0,  230, 160),   "txt": (100, 255, 210)},
]

class Mathoid:
    def __init__(self, screen_width, level=1):
        self.expr, self.answer = self.generate(level)
        self.col   = random.choice(COLORS)
        self.r     = random.randint(40, 54)
        self.x     = random.randint(self.r + 14, screen_width - self.r - 14)
        self.y     = -self.r - 10
        self.speed = 0.65 + level * 0.18 + random.uniform(0, 0.28)
        self.alive = True
        self.scale = 0.0
        self.wob   = random.uniform(0, math.pi * 2)
        self.pulse = 0.0
        self.flash = 0
        # asteroid shape: jagged polygon unit vectors, generated once
        self._shape = self._gen_shape()
        self._pts_cache = [self._shape]   # wrap so draw_asteroid can update

    def _gen_shape(self):
        n = 13
        pts = []
        for i in range(n):
            angle = (2 * math.pi * i / n)
            jag   = random.uniform(0.68, 1.0)
            pts.append((math.cos(angle) * jag, math.sin(angle) * jag))
        return pts

    def generate(self, level):
        from parser import ExpressionParser
        ops = ['+', '-'] if level < 3 else ['+', '-', '*']
        op  = random.choice(ops)
        max_n = 6 + level * 3
        a = random.randint(1, max_n)
        b = random.randint(1, max_n)
        if level >= 4 and random.random() > 0.5:
            c    = random.randint(2, 5)
            expr = f"({a}+{b})*{c}"
        else:
            expr = f"{a}{op}{b}"
        parser = ExpressionParser()
        answer = parser.evaluate(expr)
        return expr, answer

    def update(self):
        self.y    += self.speed
        self.wob  += 0.033
        self.pulse = (self.pulse + 0.06) % (math.pi * 2)
        if self.scale < 1.0:
            self.scale = min(1.0, self.scale + 0.055)
        if self.flash > 0:
            self.flash -= 1

    def draw(self, surface, font_small, font_big):
        if not self.alive:
            return

        wobble_x = int(math.sin(self.wob) * 2.0)
        cx = self.x + wobble_x
        cy = int(self.y)
        r  = int(self.r * self.scale)
        if r < 3:
            return

        shape = self._shape

        # ── outer pulsing ring (jagged) ──
        pulse_r = r + 9 + int(4 * math.sin(self.pulse))
        ring_pts = [(int(cx + bx * pulse_r), int(cy + by * pulse_r)) for bx, by in shape]
        ring_surf = pygame.Surface((surface.get_width(), surface.get_height()), pygame.SRCALPHA)
        alpha = int((0.20 + 0.12 * math.sin(self.pulse)) * 255)
        pygame.draw.polygon(ring_surf, (*self.col["ring"], alpha), ring_pts, 3)
        surface.blit(ring_surf, (0, 0))

        # ── rock body ──
        body_pts = [(int(cx + bx * r), int(cy + by * r)) for bx, by in shape]
        fill_col = (255, 255, 255) if self.flash > 0 else self.col["bg"]
        pygame.draw.polygon(surface, fill_col, body_pts)
        pygame.draw.polygon(surface, self.col["ring"], body_pts, 3)

        # ── crater texture (deterministic per instance) ──
        if self.scale >= 0.75:
            rng = random.Random(id(self))
            for _ in range(3):
                angle = rng.uniform(0, math.pi * 2)
                dist  = rng.uniform(0.18, 0.52) * r
                dot_x = int(cx + math.cos(angle) * dist)
                dot_y = int(cy + math.sin(angle) * dist)
                dot_r = max(2, int(r * rng.uniform(0.07, 0.14)))
                crater_col = tuple(min(255, max(0, c + 18)) for c in self.col["bg"])
                pygame.draw.circle(surface, crater_col, (dot_x, dot_y), dot_r)
                pygame.draw.circle(surface, self.col["ring"], (dot_x, dot_y), dot_r, 1)

        # ── expression text ──
        txt_col = (0, 0, 0) if self.flash > 0 else self.col["txt"]
        font    = font_small if len(self.expr) > 6 else font_big
        txt     = font.render(self.expr, True, txt_col)
        surface.blit(txt, txt.get_rect(center=(cx, cy)))