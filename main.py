import pygame

TILE = 32
WIDTH, HEIGHT = 25 * TILE, 15 * TILE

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
    "#.......................#",
    "#...............#########",
    "#.......................#",
    "#..........####.........#",
    "#.P.....................#",
    "#........^^.............#",
    "#########################",
]

def load_level(rows):
    solids, spikes, spawn = [], [], (0, 0)
    for y, row in enumerate(rows):
        for x, char in enumerate(row):
            rect = pygame.Rect(x * TILE, y * TILE, TILE, TILE)
            if char == "#":
                solids.append(rect)
            elif char == "^":
                spikes.append(rect)
            elif char == "P":
                spawn = rect.topleft
    return solids, spikes, spawn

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



pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pheonix")
clock = pygame.time.Clock()
solids, spikes, spawn = load_level(LEVEL)
player = pygame.FRect(spawn[0] + 5, spawn[1] + 4, 22, 28)
vel = pygame.Vector2(0, 0)
on_ground = False

running = True
while running:
    dt = min(clock.tick(60) / 1000, 1 / 30)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and on_ground:
                vel.y = -JUMP

    keys = pygame.key.get_pressed()
    vel.x = (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * SPEED
    vel.y += GRAVITY * dt
    on_ground = move(player, vel, solids, dt)

    screen.fill((24, 20, 37))

    for rect in solids:
        pygame.draw.rect(screen, (90, 80, 110), rect)
    for rect in spikes:
        points = [rect.bottomleft, rect.midtop, rect.bottomright]
        pygame.draw.polygon(screen, (220, 70, 70), points)

    pygame.draw.rect(screen, (255, 160, 50), player)
    pygame.display.flip()

pygame.quit()
