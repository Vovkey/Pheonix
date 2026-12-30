import pygame

TILE = 32
WIDTH, HEIGHT = 25 * TILE, 15 * TILE

LIVES = 5
SPEED = 220
GRAVITY = 1400
JUMP = 560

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


pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pheonix")
clock = pygame.time.Clock()
solids, spikes, spawn, goal = load_level(LEVEL)
lives = LIVES
restart = False
font = pygame.font.Font(None, 32)
player = pygame.FRect(spawn[0] + 5, spawn[1] + 4, 22, 28)
vel = pygame.Vector2(0, 0)
on_ground = False
coyote = 0
buffer = 0
ashes = []

running = True
while running:
    dt = min(clock.tick(60) / 1000, 1 / 30)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and on_ground:
                buffer = 0.12
        if event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
            if vel.y < 0:
                vel.y *= 0.5
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            die(player, vel, ashes, spikes, spawn)
            lives -= 1
        if event.type == pygame.KEYDOWN and event.key == pygame.K_BACKSPACE:
            ashes.clear()
            spikes[:] = load_level(LEVEL)[1]
            player.topleft = (spawn[0] + 5, spawn[1] + 4)
            vel.update(0, 0)

    coyote = 0.1 if on_ground else coyote -dt
    if buffer > 0 and coyote > 0:
        vel.y = -JUMP
        buffer = coyote = 0
    buffer -= dt

    keys = pygame.key.get_pressed()
    vel.x = (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * SPEED
    vel.y += GRAVITY * dt
    on_ground = move(player, vel, solids + ashes, dt)

    if player.collidelist(spikes) != -1:
        die(player, vel, ashes, spikes, spawn)
        lives -= 1

    if player.colliderect(goal):
        print("You reached the flame!")
        restart = True
    if lives <= 0:
        restart = True

    if restart:
        solids, spikes, spawn, goal = load_level(LEVEL)
        ashes.clear()
        lives = LIVES
        player.topleft = (spawn[0] + 5, spawn[1] + 4)
        vel.update(0, 0)
        restart = False

    screen.fill((24, 20, 37))

    for rect in solids:
        pygame.draw.rect(screen, (90, 80, 110), rect)
    for rect in spikes:
        points = [rect.bottomleft, rect.midtop, rect.bottomright]
        pygame.draw.polygon(screen, (220, 70, 70), points)
    for rect in ashes:
        pygame.draw.rect(screen, (150, 140, 135), rect)

    pygame.draw.rect(screen, (255, 160, 50), player)
    pygame.draw.rect(screen, (255, 220, 90), goal)
    text = font.render(f"Lives: {lives}", True, (255, 255, 255))
    screen.blit(text, (TILE + 8, 8))

    pygame.display.flip()

pygame.quit()
