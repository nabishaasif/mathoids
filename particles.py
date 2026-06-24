import pygame
import random
import math

class ParticleSystem:
    def __init__(self):
        self.particles = []
        self.labels    = []

    def burst(self, x, y, color, count=28):
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(2, 9)
            self.particles.append({
                'x': x,  'y': y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed - 1.5,
                'life': 1.0,
                'color': color,
                'r': random.uniform(2, 5)
            })

    def add_label(self, x, y, text, color):
        self.labels.append({
            'x': x, 'y': y, 'text': text,
            'color': color, 'life': 1.0,
            'vy': -2.2, 'scale': 0.0
        })

    def update_draw(self, surface, font):
        alive_p = []
        for p in self.particles:
            p['x']  += p['vx']
            p['y']  += p['vy']
            p['vy'] += 0.18
            p['life'] -= 0.022
            if p['life'] > 0:
                alive_p.append(p)
                r = max(1, int(p['r'] * p['life']))
                s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                alpha = int(p['life'] * 255)
                pygame.draw.circle(s, (*p['color'], alpha), (r, r), r)
                surface.blit(s, (int(p['x']) - r, int(p['y']) - r))
        self.particles = alive_p

        alive_l = []
        for lb in self.labels:
            lb['y']    += lb['vy']
            lb['life'] -= 0.016
            if lb['scale'] < 1.0:
                lb['scale'] = min(1.0, lb['scale'] + 0.12)
            if lb['life'] > 0:
                alive_l.append(lb)
                alpha = int(lb['life'] * 255)
                txt   = font.render(lb['text'], True, lb['color'])
                s     = pygame.Surface(txt.get_size(), pygame.SRCALPHA)
                s.blit(txt, (0, 0))
                s.set_alpha(alpha)
                surface.blit(s, s.get_rect(center=(int(lb['x']), int(lb['y']))))
        self.labels = alive_l