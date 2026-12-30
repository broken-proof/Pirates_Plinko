import pygame

fonts = {} # Each size is only loaded once

#Draws text by its centre, or by its left edge
def draw_text(screen, text, size, color, center=None, left=None):
    if size not in fonts:
        fonts[size] = pygame.font.Font(None, size)
    image = fonts[size].render(str(text), True, color)
    rect = image.get_rect(midleft=left) if left else image.get_rect(center=center)
    screen.blit(image, rect)
