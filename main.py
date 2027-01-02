import math
import random
from array import array

import pygame

TILE = 32
WIDTH, HEIGHT = 25 * TILE, 15 * TILE

LIVES = 5
SPEED = 220
GRAVITY = 1400
JUMP = 560

FIRE = [(255, 110, 30), (255, 180, 60), (255, 230, 120)]
ASH = [(150, 140, 135), (100, 92, 100)]

LEVEL = [
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#.....................G.#",
    "#...............#########",
    "#.......................#",
    "#.......................#",
    "#.P.....................#",
    "#........^^.............#",
    "#########################",
]

EMPTY = "#.......................#"

PIT = [EMPTY] * 13 + [
    "#.P....^^^^^^^^^^....G..#",
    "#########################",
]

WALL = [EMPTY] * 8 + ["#...........#...........#"] * 5 + [
    "#.P.........#.........G.#",
    "#########################",
]

POOL = [EMPTY] * 11 + [
    "#.P...................G.#",
    "######~~~~~~~~~~~~~######",
    "######~~~~~~~~~~~~~######",
    "#########################",
]

GUST = [EMPTY] * 3 + ["#........ww.............#"] * 2 + [
    "#........ww.#...........#"] * 8 + [
    "#.P......ww.#..^^.....G.#",
    "#########################",
    ]


LEVELS = [LEVEL, PIT, WALL, POOL, GUST]

HINTS = [
    "A/D: move   SPACE: jump   R: become ash",
    "Your ashes smother spikes",
    "Press R in midair to leave a step",
    "Ash floats",
    "Ride the wind",
]

def load_level(rows):
    solids, spikes, spawn = [], [], (0, 0)
    goal = None
    for y, row in enumerate(rows):
        for x, char in enumerate(row):
            rect = pygame.Rect(x * TILE, y * TILE, TILE, TILE)
            if char == "#":
                solids.append(rect)
            elif char == "G":
                goal = rect
            elif char == "^":
                spikes.append(rect)
            elif char == "P":
                spawn = rect.topleft
    return solids, spikes, spawn, goal

def load_water(rows, mark="~"):
    return [pygame.Rect(x * TILE, y * TILE, TILE, TILE)
        for y, row in enumerate(rows)
        for x, char in enumerate(row) if char == mark]

def move(player, vel, solids, dt):
    player.x += vel.x * dt
    for tile in solids:
        if player.colliderect(tile):
            if vel.x > 0:
                player.right = tile.left
            elif vel.x < 0:
                player.left = tile.right

    on_ground = False
    player.y += vel.y * dt
    for tile in solids:
        if player.colliderect(tile):
            if vel.y > 0:
                player.bottom = tile.top
                on_ground = True
            elif vel.y < 0:
                player.top = tile.bottom
            vel.y = 0
    return on_ground

def die(player, vel, ashes, spikes, spawn):
    sounds["die"].play()
    burst(particles, player.center, ASH + FIRE)
    hit = [s for s in spikes if player.colliderect(s)]
    if hit:
        for spike in hit:
            spikes.remove(spike)
            ashes.append(pygame.Rect(spike.x, spike.y + TILE // 2, TILE, TILE // 2))
    else:
        x = round(player.centerx) - TILE // 2
        y = round(player.bottom) - TILE // 2
        ashes.append(pygame.Rect(x, y, TILE, TILE // 2))

    player.topleft = (spawn[0] + 5, spawn[1] + 4)
    vel.update(0, 0)
    ashes[:] = [a for a in ashes if not a.colliderect(player)]
    burst(particles, player.center, FIRE, 40)

def draw_flame(screen, x, y, size, t):
    sway = math.sin(t * 8 + x) * size * 0.15
    for s, color in ((size, (255, 110, 30)), (size * 0.55, (255, 220, 80))):
        points = [(x - s * 0.3, y), (x - s * 0.5, y - s * 0.45),
            (x + sway, y - s * 1.4),
            (x + s * 0.5, y - s * 0.45), (x + s * 0.3, y)]
        pygame.draw.polygon(screen, color, points)

def draw_player(screen, p, f, t):
    cx, cy = p.center
    draw_flame(screen, cx - f * 11, p.bottom - 3, 11, t)
    draw_flame(screen, cx, p.top + 8, 9, t)
    pygame.draw.ellipse(screen, (240, 90, 40), (p.x, p.y + 4, p.width, p.height - 4))
    pygame.draw.ellipse(screen, (255, 180, 70), (cx - 6 + f * 2, cy, 12, 12))
    pygame.draw.circle(screen, (255, 255, 255), (cx + f * 4, cy - 3), 4)
    pygame.draw.circle(screen, (20, 15, 30), (cx + f * 5, cy - 3), 2)
    beak = [(cx + f * 9, cy - 2), (cx + f * 16, cy + 1), (cx + f * 9, cy + 4)]
    pygame.draw.polygon(screen, (255, 210, 60), beak)

def draw_goal(screen, g, t):
    radius = 21 + 3 * math.sin(t * 4)
    pygame.draw.circle(screen, (130, 90, 50), g.center, radius, 2)
    bowl = [(g.left + 3, g.bottom - 12), (g.right - 3, g.bottom - 12), (g.right - 10, g.bottom - 3), (g.left + 10, g.bottom - 3)]
    pygame.draw.polygon(screen, (200, 160, 70), bowl)
    draw_flame(screen, g.centerx, g.bottom - 12, 15, t)

def draw_lives(screen, lives, total, t):
    for i in range(total):
        x = TILE + 18 + i * 22
        if i < lives:
            draw_flame(screen, x, 28, 13, t)
        else:
            pygame.draw.circle(screen, (80, 70, 85), (x, 23), 5)

def burst(particles, pos, colors, count=30):
    for _ in range(count):
        vel = pygame.Vector2(random.uniform(40, 220), 0)
        vel.rotate_ip(random.uniform(0, 360))
        life = random.uniform(0.3, 0.8)
        particles.append([pygame.Vector2(pos), vel, life, random.choice(colors)])

def lose_life(particles, lives):
    lives -= 1
    pos = (TILE + 18 + lives * 22, 23)
    burst(particles, pos, FIRE, 40)
    for _ in range(12):
        vel = pygame.Vector2(random.uniform(-25, 25), random.uniform(-120, -60))
        particles.append([pygame.Vector2(pos), vel, 1.2, (170, 165, 180)])
    return lives

def goal_embers(particles, g):
    if random.random() < 0.3:
        pos = pygame.Vector2(g.centerx + random.uniform(-9, 9), g.bottom - 18)
        vel = pygame.Vector2(random.uniform(-20, 20), random.uniform(-130, -80))
        particles.append([pos, vel, random.uniform(0.4, 0.9), random.choice(FIRE)])

def update_particles(screen, particles, dt):
    for p in particles:
        pos, vel = p[0], p[1]
        vel.y += 300 * dt
        pos += vel * dt
        p[2] -= dt
        if p[2] > 0:
            pygame.draw.circle(screen, p[3], pos, 1 + p[2] * 5)
    particles[:] = [p for p in particles if p[2] > 0]

def center(screen, font, msg, y, color=(235, 230, 255)):
    img = font.render(msg, True, color)
    screen.blit(img, img.get_rect(center=(WIDTH // 2, y)))

def dim(screen):
    shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 150))
    screen.blit(shade, (0, 0))

def make_title_bg():
    bg = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):
        k = y / HEIGHT
        color = (20 + 110 * k, 14 + 30 * k, 40 + 10 * k)
        pygame.draw.line(bg, color, (0, y), (WIDTH, y))
    rng = random.Random(7)
    for base, color in ((350, (60, 30, 62)), (400, (32, 18, 42))):
        points = [(0, HEIGHT)]
        for x in range(0, WIDTH + 1, 80):
            points.append((x, base + rng.randint(-45, 35)))
        points.append((WIDTH, HEIGHT))
        pygame.draw.polygon(bg, color, points)
    return bg

def draw_title_sky(screen, t):
    for i in range(50):
        pos = (i * 137 % WIDTH, i * 89 % 260)
        glow = 140 + 100 * math.sin(t * 2 + i)
        pygame.draw.circle(screen, (glow, glow, glow), pos, 1)
    for i in range(30):
        y = HEIGHT - (t * (25 + i % 7 * 8) + i * 53) % HEIGHT
        x = i * 97 % WIDTH + math.sin(t + i) * 15
        pygame.draw.circle(screen, FIRE[i % 3], (x, y), 1 + i % 3)

def make_sound(f0, f1, duration, volume=0.3, noise=0.0):
    n = int(44100 * duration)
    phase, data = 0, array("h")
    for i in range(n):
        k = i / n
        phase += math.tau * (f0 + (f1 - f0) * k) / 44100
        wave = (1 - noise) * math.sin(phase) + noise * random.uniform(-1, 1)
        data.append(int(wave * (1 - k) ** 2 * volume * 32767))
    return pygame.mixer.Sound(buffer=data)

pygame.mixer.pre_init(44100, -16, 1, 512, allowedchanges=0)
pygame.init()
sounds = {
    "jump": make_sound(300, 620, 0.15),
    "die": make_sound(400, 60, 0.4, noise=0.5),
    "win": make_sound(440, 1320, 0.8),
}
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pheonix")
clock = pygame.time.Clock()
lives = LIVES
restart = False
font = pygame.font.SysFont("dejavusans,liberationsans,notosans", 22, bold=True)
vel = pygame.Vector2(0, 0)
on_ground = False
coyote = 0
facing = 1
buffer = 0
ashes = []
particles = []
state = "title"
level_index = 0
solids, spikes, spawn, goal = load_level(LEVELS[level_index])
water = load_water(LEVELS[level_index])
wind = load_water(LEVELS[level_index], "w")
player = pygame.FRect(spawn[0] + 5, spawn[1] + 4, 22, 28)
trans = None
trans_t = 0
pending = None
overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
title_bg = make_title_bg()
run_time = 0
win_t = 0
big = pygame.font.Font(None, 96)
shake = 0
freeze = 0
last_lives = LIVES


running = True
while running:
    dt = min(clock.tick(60) / 1000, 1 / 30)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and trans is None:
            key = event.key
            if state == "title" and key in (pygame.K_RETURN, pygame.K_SPACE):
                pending, trans, trans_t = "play", "out", 0
            if state == "title" and key == pygame.K_ESCAPE:
                running = False
            elif state == "play" and key in (pygame.K_ESCAPE, pygame.K_p):
                state = "pause"
            elif state == "pause" and key in (pygame.K_ESCAPE, pygame.K_p):
                state = "play"
            elif state == "pause" and key == pygame.K_t:
                pending, trans, trans_t = "title", "out", 0
            elif state == "win" and key == pygame.K_RETURN and win_t > 0.8:
                level_index = (level_index + 1) % len(LEVELS)
                pending = "play" if level_index else "title"
                trans, trans_t = "out", 0
        if state != "play" or trans:
            continue
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                buffer = 0.12
        if event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
            if vel.y < 0:
                vel.y *= 0.5
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            die(player, vel, ashes, spikes, spawn)
            lives = lose_life(particles, lives)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_BACKSPACE:
            restart = True

    step = 0 if freeze > 0 or state != "play" or trans else dt
    if state == "play" and not trans:
        run_time += dt
    elif state == "win":
        win_t += dt
    freeze -= dt

    coyote = 0.1 if on_ground else coyote -dt
    if buffer > 0 and coyote > 0:
        vel.y = -JUMP
        sounds["jump"].play()
        buffer = coyote = 0
    buffer -= dt

    keys = pygame.key.get_pressed()
    vel.x = (keys[pygame.K_d] - keys[pygame.K_a]) * SPEED
    if vel.x:
        facing = 1 if vel.x > 0 else -1
    vel.y += GRAVITY * step
    if step and player.collidelist(wind) != -1:
        vel.y = max(vel.y - 3000 * step, -320)
    on_ground = move(player, vel, solids + ashes, step)

    if step:
        for ash in ashes:
            if ash.collidelist(water) != -1:
                surface = any(w.collidepoint(ash.center) for w in water)
                if surface:
                    ash.y -= 2

    if state == "play" and not trans and player.collidelist(water) != -1:
        die(player, vel, ashes, spikes, spawn)
        lives = lose_life(particles, lives)

    if step:
       for ash in ashes:
          if ash.collidelist(wind) != -1:
             ash.y -= 2

    if player.collidelist(spikes) != -1:
        die(player, vel, ashes, spikes, spawn)
        lives = lose_life(particles, lives)

    if lives < last_lives:
        freeze, shake = 0.08, 0.25
    last_lives = lives

    if player.colliderect(goal) and (state == "play" and player.colliderect(goal)):
            burst(particles, goal.center, FIRE, 100)
            burst(particles, goal.center, [(255, 255, 255), (255, 230, 120)], 40)
            state = "win"
            sounds["win"].play()
            win_t = 0
    if lives <= 0:
        restart = True

    if trans:
        trans_t += dt / 0.35
        if trans_t >= 1:
            if trans == "out":
                state, restart = pending, True
                trans, trans_t = "in", 0
            else:
                trans = None

    if restart:
        solids, spikes, spawn, goal = load_level(LEVELS[level_index])
        water = load_water(LEVELS[level_index])
        wind = load_water(LEVELS[level_index], "w")
        ashes.clear()
        lives = LIVES
        player.topleft = (spawn[0] + 5, spawn[1] + 4)
        vel.update(0, 0)
        run_time = 0
        restart = False

    screen.fill((24, 20, 37))

    for rect in solids:
        pygame.draw.rect(screen, (90, 80, 110), rect)
    for rect in spikes:
        points = [rect.bottomleft, rect.midtop, rect.bottomright]
        pygame.draw.polygon(screen, (220, 70, 70), points)
    for w in water:
        pygame.draw.rect(screen, (40, 100, 170), w)
        if w.y == 12 * TILE:
            y = w.y + 3 + math.sin(pygame.time.get_ticks() / 250 + w.x) * 2
            pygame.draw.line(screen, (140, 200, 240), (w.x, y), (w.right, y), 2)
    for w in wind:
        for i in range(2):
            x = w.x + 8 + i * 16
            y = w.bottom - (pygame.time.get_ticks() / 6 + w.x * 3 + i * 17) % TILE
            pygame.draw.line(screen, (110, 120, 160), (x, y), (x, y - 7), 2)
    for rect in ashes:
        pygame.draw.rect(screen, (150, 140, 135), rect)


    t = pygame.time.get_ticks() / 1000
    draw_goal(screen, goal, t)
    if state != "win":
        draw_player(screen, player, facing, t)
    if shake > 0:
        shake -= dt
        screen.scroll(random.randint(-5, 5), random.randint(-5, 5))
    draw_lives(screen, lives, LIVES, t)

    if state != "pause":
        goal_embers(particles, goal)
    update_particles(screen, particles, 0 if state == "pause" else dt)


    if state != "title":
        center(screen, font, HINTS[level_index], 70, (180, 170, 200))
        label = font.render(f"Level {level_index + 1}/{len(LEVELS)}", True, (235, 230, 255))
        screen.blit(label, label.get_rect(topright=(WIDTH - TILE - 8, 10)))

    if state == "title":
        screen.blit(title_bg, (0, 0))
        draw_title_sky(screen, t)
    if state != "play":
        dim(screen)
    if state == "title":
        y = 170 - abs(math.sin(t * 3)) * 12
        center(screen, big, "PHEONIX", y, (255, 150, 50))
        left = WIDTH // 2 - big.size("PHEONIX")[0] / 2
        i_x = left + big.size("PHEON")[0] + big.size("I")[0] / 2
        draw_flame(screen, i_x, y - 35, 14, t)

        if int(t * 2) % 2 == 0:
            last = level_index == len(LEVELS) - 1
            hint = "all clear! ENTER for title" if last else "ENTER to start"
            center(screen, font, hint, 360)
    elif state == "pause":
        center(screen, big, "PAUSED", 180)
        center(screen, font, "ESC: resume      T: title", 270)
    elif state == "win":
        center(screen, big, "REBORN!", 140, (255, 220, 90))
        score = 3 if lives >= 4 else 2 if lives >= 2 else 1
        for i in range(score):
            if win_t > 0.4 + i * 0.3:
                x = WIDTH // 2 + (i - (score - 1) / 2) * 60
                draw_flame(screen, x, 260, 30, t)
        center(screen, font, f"{run_time:.1f}s      deaths: {LIVES - lives}", 310)
        if win_t > 0.8:
            last = level_index == len(LEVELS) - 1
            hint = "all clear! ENTER for title" if last else "ENTER for next level"
            center(screen, font, hint, 360)

    if trans:
        k = min(trans_t, 1)
        k = k * k * (3 - 2 * k)
        max_r = math.hypot(WIDTH, HEIGHT)
        r = max_r * (1 - k if trans == "out" else k)
        overlay.fill((10, 8, 20, 255))
        pygame.draw.circle(overlay, (0, 0, 0, 0), player.center, r)
        screen.blit(overlay, (0, 0))

    pygame.display.flip()

pygame.quit()
