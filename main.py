import pygame
import sys
import random
import math
from mathoid   import Mathoid
from particles import ParticleSystem
from hud       import HUD
from parser    import ExpressionParser
from sounds    import SoundManager

pygame.init()

# ── FULLSCREEN ──
info = pygame.display.Info()
W, H = info.current_w, info.current_h
screen = pygame.display.set_mode((W, H), pygame.FULLSCREEN)
pygame.display.set_caption("MATHOIDS")
clock = pygame.time.Clock()

# ── fonts ──
pygame.font.init()
try:
    FONT_S   = pygame.font.SysFont("Courier New", 15, bold=True)
    FONT_M   = pygame.font.SysFont("Courier New", 18, bold=True)
    FONT_L   = pygame.font.SysFont("Courier New", 24, bold=True)
    FONT_XL  = pygame.font.SysFont("Courier New", 52, bold=True)
    FONT_XXL = pygame.font.SysFont("Courier New", 96, bold=True)
except:
    FONT_S   = pygame.font.SysFont(None, 15)
    FONT_M   = pygame.font.SysFont(None, 18)
    FONT_L   = pygame.font.SysFont(None, 24)
    FONT_XL  = pygame.font.SysFont(None, 52)
    FONT_XXL = pygame.font.SysFont(None, 96)

# ── stars ──
def make_stars(n=180):
    return [{'x': random.randint(0, W), 'y': random.randint(0, H),
             'r': random.uniform(0.3, 1.8), 'spd': random.uniform(0.06, 0.35),
             'bright': random.random(), 'twinkle': random.uniform(0, 6.28)}
            for _ in range(n)]

def draw_bg(surface, stars, frame):
    surface.fill((4, 5, 14))
    for s in stars:
        s['y'] = (s['y'] + s['spd']) % H
        s['twinkle'] += 0.04
        alpha = int((0.3 + 0.55 * s['bright'] *
                     (0.7 + 0.3 * math.sin(s['twinkle']))) * 255)
        col = (max(0, min(255, alpha)), max(0, min(255, alpha)), 255)
        pygame.draw.circle(surface, col,
                           (int(s['x']), int(s['y'])), max(1, int(s['r'])))
    # scrolling grid
    col_g = (18, 36, 90, 22)
    off   = int(frame * 0.4) % 50
    grid_s = pygame.Surface((W, H), pygame.SRCALPHA)
    for y in range(-50 + off, H, 50):
        pygame.draw.line(grid_s, col_g, (0, y), (W, y), 1)
    surface.blit(grid_s, (0, 0))
    # nebula patches
    for (nx, ny, nr, nc) in [
        (W*0.2, H*0.3, 160, (30,  0, 60, 18)),
        (W*0.8, H*0.6, 120, ( 0, 20, 60, 14)),
        (W*0.5, H*0.8, 100, ( 0, 40, 60, 12))]:
        nb = pygame.Surface((int(nr*2), int(nr*2)), pygame.SRCALPHA)
        pygame.draw.circle(nb, nc, (int(nr), int(nr)), int(nr))
        surface.blit(nb, (int(nx-nr), int(ny-nr)))
    # danger zone
    dz = pygame.Surface((W, 58), pygame.SRCALPHA)
    dz.fill((255, 30, 60, 18))
    surface.blit(dz, (0, H - 58))
    pygame.draw.line(surface, (255, 30, 60), (0, H-58), (W, H-58), 1)
    dz_txt = FONT_S.render("  DANGER ZONE  ", True, (255, 60, 90))
    surface.blit(dz_txt, (14, H - 46))

def draw_input_box(surface, text, active):
    rect = pygame.Rect(W//2 - 180, H - 68, 360, 50)
    pygame.draw.rect(surface, (6, 8, 28), rect, border_radius=12)
    border_col = (0, 220, 255) if active else (20, 36, 90)
    pygame.draw.rect(surface, border_col, rect, 2, border_radius=12)
    label = FONT_S.render("TYPE ANSWER  +  PRESS ENTER", True, (28, 48, 100))
    surface.blit(label, label.get_rect(centerx=W//2, y=H - 84))
    if text:
        t = FONT_L.render(text, True, (0, 230, 255))
        surface.blit(t, t.get_rect(center=rect.center))
    else:
        ph = FONT_M.render("_ _ _", True, (26, 55, 100))
        surface.blit(ph, ph.get_rect(center=rect.center))

def show_game_over(surface, score):
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((4, 5, 14, 210))
    surface.blit(overlay, (0, 0))
    go  = FONT_XL.render("GAME  OVER", True, (255, 51, 102))
    sc  = FONT_L.render(f"Final Score:  {score}", True, (0, 230, 255))
    rst = FONT_M.render("Press  R  to  restart      ESC  to  quit",
                        True, (40, 80, 140))
    surface.blit(go,  go.get_rect(center=(W//2, H//2 - 50)))
    surface.blit(sc,  sc.get_rect(center=(W//2, H//2 + 14)))
    surface.blit(rst, rst.get_rect(center=(W//2, H//2 + 62)))

# ══════════════════════════════════════════
#   ASTEROID DRAW HELPER
# ══════════════════════════════════════════
def draw_asteroid(surface, cx, cy, r, col, expr,
                  wob, pulse, scale, flash,
                  font_small, font_big, pts_cache):
    r = int(r * scale)
    if r < 3:
        return
    if pts_cache[0] is None:
        n_pts    = 12
        base_pts = []
        for i in range(n_pts):
            angle = (2 * math.pi * i / n_pts)
            jag   = random.uniform(0.70, 1.0)
            base_pts.append((math.cos(angle)*jag, math.sin(angle)*jag))
        pts_cache[0] = base_pts

    base_pts = pts_cache[0]

    # pulsing outer ring
    pulse_r  = r + 9 + int(4 * math.sin(pulse))
    ring_pts = [(int(cx + bx*pulse_r), int(cy + by*pulse_r))
                for bx, by in base_pts]
    ring_surf = pygame.Surface((W, H), pygame.SRCALPHA)
    alpha     = int((0.18 + 0.10 * math.sin(pulse)) * 255)
    pygame.draw.polygon(ring_surf, (*col["ring"], alpha), ring_pts, 3)
    surface.blit(ring_surf, (0, 0))

    # rock body
    body_pts = [(int(cx + bx*r), int(cy + by*r)) for bx, by in base_pts]
    fill_col = (255, 255, 255) if flash > 0 else col["bg"]
    pygame.draw.polygon(surface, fill_col, body_pts)
    pygame.draw.polygon(surface, col["ring"], body_pts, 3)

    # crater texture
    if scale >= 0.8:
        rng = random.Random(id(pts_cache))
        for _ in range(3):
            angle = rng.uniform(0, math.pi * 2)
            dist  = rng.uniform(0.2, 0.55) * r
            dot_x = int(cx + math.cos(angle) * dist)
            dot_y = int(cy + math.sin(angle) * dist)
            dot_r = max(2, int(r * rng.uniform(0.07, 0.13)))
            crater_col = tuple(min(255, max(0, c+15)) for c in col["bg"])
            pygame.draw.circle(surface, crater_col, (dot_x, dot_y), dot_r)
            pygame.draw.circle(surface, col["ring"],
                               (dot_x, dot_y), dot_r, 1)

    # expression text
    txt_col = (0, 0, 0) if flash > 0 else col["txt"]
    font    = font_small if len(expr) > 6 else font_big
    txt     = font.render(expr, True, txt_col)
    surface.blit(txt, txt.get_rect(center=(cx, cy)))

# ══════════════════════════════════════════
#   SPLASH SCREEN
# ══════════════════════════════════════════
def draw_splash_title(surface, frame):
    title    = "MATHOIDS"
    colors   = [(0,238,255),(180,80,255),(0,255,200),
                (255,220,60),(255,80,160)]
    letter_w = 70
    total_w  = len(title) * letter_w
    start_x  = W//2 - total_w//2

    for i, ch in enumerate(title):
        t    = frame * 0.04 + i * 0.55
        glow = 0.5 + 0.5 * math.sin(t)
        col  = colors[i % len(colors)]
        glow_col = tuple(min(255, int(c*(0.3+0.4*glow))) for c in col)
        big = FONT_XXL.render(ch, True, glow_col)
        cx   = start_x + i*letter_w + letter_w//2
        cy   = H//2 - 80
        
        # FIX: Yahan 'else cx' ki jagah 'else 0' kar diya hai
        offset_x = random.randint(-1, 1) if glow > 0.9 else 0
        surface.blit(big, big.get_rect(center=(cx + offset_x, cy)))
        
        sharp = FONT_XXL.render(ch, True, col)
        surface.blit(sharp, sharp.get_rect(center=(cx, cy)))

def show_splash(stars, sm):
    frame      = 0
    demo_roids = []
    for _ in range(6):
        demo_roids.append({
            'x':   random.randint(80, W-80),
            'y':   random.randint(H//2+60, H-120),
            'r':   random.randint(30, 48),
            'vx':  random.uniform(-0.6, 0.6),
            'vy':  random.uniform(-0.3, 0.3),
            'col': random.choice([
                {"bg":(10,24,64), "ring":(77,159,255), "txt":(160,208,255)},
                {"bg":(26,0,48),  "ring":(204,68,255), "txt":(224,160,255)},
                {"bg":(0,26,32),  "ring":(0,255,204),  "txt":(128,255,232)},
            ]),
            'expr': random.choice(["3+4","12*2","7-3","(2+3)*4","8+9"]),
            'wob':   random.uniform(0, 6.28),
            'pulse': 0.0,
            'pts':   [None],
        })

    while True:
        frame += 1
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                # ── any key sound + music fadeout ──
                sm.fadeout_music(800)
                return

        surf = pygame.Surface((W, H))
        draw_bg(surf, stars, frame)

        for d in demo_roids:
            d['x']    = (d['x'] + d['vx']) % W
            d['y']    = (d['y'] + d['vy']) % H
            d['wob']  += 0.03
            d['pulse'] = (d['pulse'] + 0.05) % (math.pi*2)
            draw_asteroid(surf, int(d['x']), int(d['y']), d['r'],
                          d['col'], d['expr'], d['wob'], d['pulse'],
                          1.0, 0, FONT_S, FONT_M, d['pts'])

        draw_splash_title(surf, frame)

        sub = FONT_L.render("A  MATH  ARCADE  GAME", True, (60, 100, 180))
        surf.blit(sub, sub.get_rect(center=(W//2, H//2 - 10)))

        if (frame // 30) % 2 == 0:
            pk = FONT_M.render("PRESS  ANY  KEY  TO  START",
                               True, (0, 200, 255))
            surf.blit(pk, pk.get_rect(center=(W//2, H//2 + 55)))

        hint = FONT_S.render(
            "Type the answer to destroy asteroids before they reach the danger zone!",
            True, (40, 70, 120))
        surf.blit(hint, hint.get_rect(center=(W//2, H - 80)))

        screen.blit(surf, (0, 0))
        pygame.display.flip()
        clock.tick(60)

# ══════════════════════════════════════════
#   MAIN GAME LOOP
# ══════════════════════════════════════════
def run_game(sm):
    stars       = make_stars()
    moids       = []
    ps          = ParticleSystem()
    hud         = HUD(W, H, FONT_M, FONT_L)
    parser      = ExpressionParser()

    typed_text  = ""
    spawn_timer = 0
    spawn_int   = 210
    frame       = 0
    game_over   = False
    shake_t     = 0

    # start background music for gameplay
    sm.play_music()

    while True:
        frame += 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()

                if game_over:
                    if event.key == pygame.K_r:
                        return   # restart

                elif event.key == pygame.K_RETURN:
                    if typed_text.lstrip('-').isdigit():
                        num = int(typed_text)
                        hit = False
                        for m in moids:
                            if m.alive and m.answer == num:
                                m.alive = False
                                hit     = True

                                # ── CORRECT SOUND ──
                                sm.play("correct")

                                ps.burst(m.x, m.y, m.col["ring"], 32)
                                ps.add_label(m.x, m.y - m.r - 10,
                                             f"{m.expr} = {m.answer}",
                                             m.col["ring"])
                                leveled = hud.correct()
                                pts     = hud.add_score(hud.level)
                                ps.add_label(m.x, m.y + m.r + 14,
                                             f"+{pts}", (255, 233, 77))
                                if leveled:
                                    ps.add_label(W//2, H//2,
                                                 f"LEVEL  {hud.level}!",
                                                 (255, 233, 77))
                                    spawn_int = max(70, 210 - hud.level*18)
                                break

                        if not hit:
                            # ── WRONG SOUND ──
                            sm.play("wrong")
                            hud.wrong()
                            shake_t = 14
                            ps.add_label(W//2, H//2 - 20,
                                         "WRONG!", (255, 68, 85))
                    typed_text = ""

                elif event.key == pygame.K_BACKSPACE:
                    typed_text = typed_text[:-1]
                elif event.unicode in "0123456789-" and len(typed_text) < 6:
                    typed_text += event.unicode

        if not game_over:
            spawn_timer += 1
            if spawn_timer >= spawn_int:
                spawn_timer = 0
                moids.append(Mathoid(W, hud.level))

            for m in moids:
                if m.alive:
                    m.update()
                    if m.y - m.r > H:
                        m.alive   = False
                        shake_t   = 20
                        ps.burst(m.x, H-20, (255, 68, 85), 18)
                        ps.add_label(m.x, H-70, "-1 LIFE", (255, 68, 85))
                        died = hud.lose_life()
                        if died:
                            game_over = True
                            # ── GAME OVER SOUND + music fadeout ──
                            sm.play("gameover")
                            sm.fadeout_music(2000)

            moids = [m for m in moids
                     if m.alive or m.y - m.r < H + 10]

        # ── draw ──
        ox, oy = 0, 0
        if shake_t > 0:
            ox = random.randint(-6, 6)
            oy = random.randint(-4, 4)
            shake_t -= 1

        draw_surf = pygame.Surface((W, H))
        draw_bg(draw_surf, stars, frame)
        for m in moids:
            m.draw(draw_surf, FONT_S, FONT_M)
        ps.update_draw(draw_surf, FONT_M)
        hud.draw(draw_surf)
        draw_input_box(draw_surf, typed_text, True)

        screen.fill((4, 5, 14))
        screen.blit(draw_surf, (ox, oy))

        if game_over:
            show_game_over(screen, hud.score)

        pygame.display.flip()
        clock.tick(60)

# ══════════════════════════════════════════
#   ENTRY POINT
# ══════════════════════════════════════════
stars = make_stars()
sm    = SoundManager()
sm.play_music()          # music starts on splash screen

while True:
    show_splash(stars, sm)
    run_game(sm)