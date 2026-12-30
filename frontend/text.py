from pathlib import Path
import pygame

FONT_FOLDER = Path(__file__).parent / "assets" / "fonts"
fonts = {} # Each font is only loaded once

#Title uses the pirate font
def get_font(size, title=False, italic=False):
    key = (size, title, italic)
    if key not in fonts:
        name = "PirataOne-Regular.ttf" if title else "VarelaRound-Regular.ttf"
        font = pygame.font.Font(FONT_FOLDER / name, size)
        font.italic = italic
        font.align = pygame.FONT_CENTER # For text on several lines
        fonts[key] = font
    return fonts[key]

#Places text by its centre, left edge or top edge
#Wrap is the width where it moves to a new line, 0 for never
#Max_width shrinks the text until it fits, 0 for never
def draw_text(screen, text, size, color, center=None, left=None, top=None, wrap=0, max_width=0, title=False, italic=False):
    while max_width and get_font(size, title, italic).size(str(text))[0] > max_width:
        size -= 1
    image = get_font(size, title, italic).render(str(text), True, color, None, wrap)
    if left:
        rect = image.get_rect(midleft=left)
    elif top:
        rect = image.get_rect(midtop=top)
    else:
        rect = image.get_rect(center=center)
    screen.blit(image, rect)
