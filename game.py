import pygame

pygame.init()

WINDOW_X, WINDOW_Y = 1280, 246

screen = pygame.display.set_mode((WINDOW_X, WINDOW_Y))

clock = pygame.time.Clock()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((0, 0, 0))

    pygame.display.flip()

    clock.tick(60)  # limits FPS to 60

pygame.quit()


print("test")