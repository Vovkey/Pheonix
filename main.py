import pygame

TILE = 32
WIDTH, HEIGHT = 25 * TILE, 15 * TILE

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

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pheonix")
clock = pygame.time.Clock()
solids, spikes, spawn = load_level(LEVEL)

running = True
while running:
    dt = min(clock.tick(60) / 1000, 1 / 30)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((24, 20, 37))

    for rect in solids:
        pygame.draw.rect(screen, (90, 80, 110), rect)
    for rect in spikes:
        points = [rect.bottomleft, rect.midtop, rect.bottomright]
        pygame.draw.polygon(screen, (220, 70, 70), points)

    pygame.display.flip()

pygame.quit()
