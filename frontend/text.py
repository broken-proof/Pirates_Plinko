import pygame

fonts = {} # Each font is only loaded once

def get_font(size, italic=False):
    if (size, italic) not in fonts:
        font = pygame.font.Font(None, size)
        font.italic = italic
        font.align = pygame.FONT_CENTER # For text on several lines
        fonts[(size, italic)] = font
    return fonts[(size, italic)]

#Places text by its centre, left edge or top edge
#Wrap is the width where it moves to a new line, 0 for never
def draw_text(screen, text, size, color, center=None, left=None, top=None, wrap=0, italic=False):
    image = get_font(size, italic).render(str(text), True, color, None, wrap)
    if left:
        rect = image.get_rect(midleft=left)
    elif top:
        rect = image.get_rect(midtop=top)
    else:
        rect = image.get_rect(center=center)
    screen.blit(image, rect)
