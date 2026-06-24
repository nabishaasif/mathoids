import pygame

class HUD:
    def __init__(self, W, H, font, big_font):
        self.W, self.H   = W, H
        self.font        = font
        self.big_font    = big_font
        self.score       = 0
        self.lives       = 3
        self.level       = 1
        self.streak      = 0
        self.answered    = 0
        self.level_prog  = 0.0

    def add_score(self, level):
        mult = 2 if self.streak > 2 else 1
        pts  = 100 * level * mult
        self.score += pts
        return pts

    def correct(self):
        self.streak   += 1
        self.answered += 1
        self.level_prog = (self.answered % 3) / 3.0
        new_level = min(1 + self.answered // 3, 8)
        leveled_up = new_level > self.level
        self.level = new_level
        return leveled_up

    def wrong(self):
        self.streak = 0

    def lose_life(self):
        self.lives -= 1
        return self.lives <= 0

    def draw(self, surface):
        W, H = self.W, self.H

        # top bar background
        pygame.draw.rect(surface, (6, 7, 16), (0, 0, W, 46))
        pygame.draw.line(surface, (14, 20, 50), (0, 46), (W, 46), 1)

        # score
        s = self.font.render(f"SCORE  {self.score}", True, (0, 230, 255))
        surface.blit(s, (18, 14))

        # level
        lv = self.big_font.render(f"LV {self.level}", True, (255, 230, 60))
        surface.blit(lv, lv.get_rect(centerx=W // 2, y=12))

        # streak
        if self.streak > 1:
            st = self.font.render(f"x{self.streak} STREAK", True, (255, 110, 200))
            surface.blit(st, st.get_rect(right=W - 18, y=14))

        # lives as hearts  (drawn after streak so it overwrites if needed)
        hearts = "♥ " * self.lives + "♡ " * (3 - self.lives)
        hf = self.font.render(hearts.strip(), True, (255, 80, 120))
        surface.blit(hf, hf.get_rect(right=W - 18, y=14))

        # level progress bar
        bar_y = 46
        pygame.draw.rect(surface, (10, 12, 34), (0, bar_y, W, 4))
        fill_w = int(W * self.level_prog)
        if fill_w > 0:
            pygame.draw.rect(surface, (0, 220, 255), (0, bar_y, fill_w, 4))