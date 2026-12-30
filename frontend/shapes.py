#Smooth shapes shared by every screen
from functools import lru_cache
import pygame

from config import *

SCALE = 3

#Paints 3x bigger, then shrinks it so the edges are smooth
#Paint is a function that takes the big surface
def smooth(size, paint):
    big = pygame.Surface((size[0] * SCALE, size[1] * SCALE), pygame.SRCALPHA)
    paint(big)
    return pygame.transform.smoothscale(big, size)

#Scales numbers up for use inside a paint function
def big(*numbers):
    return [number * SCALE for number in numbers]

#Boxes are saved, so each one is only painted once
@lru_cache(maxsize=None)
def make_box(size, color, radius, border, border_width):
    def paint(surface):
        rect = surface.get_rect()
        if color:
            pygame.draw.rect(surface, color, rect, border_radius=radius * SCALE)
        if border:
            pygame.draw.rect(surface, border, rect, border_width * SCALE, border_radius=radius * SCALE)
    return smooth(size, paint)

#Color is None for only an outline
def draw_box(screen, rect, color, radius=12, border=None, border_width=3, shadow=False):
    rect = pygame.Rect(rect)
    if shadow:
        screen.blit(make_box(rect.size, (0, 0, 0, 80), radius, None, 0), rect.move(0, 5))
    screen.blit(make_box(rect.size, color, radius, border, border_width), rect)

#Mixes two colours, 0 is all first and 1 is all second
def mix(first, second, amount):
    return tuple(int(a + (b - a) * amount) for a, b in zip(first, second))

#Wooden button that lifts when hovered
def draw_button(screen, rect, is_hovered, is_main):
    color = GOLD if is_main else PARCHMENT
    draw_box(screen, rect.move(0, 5), mix(color, DARK, 0.55), 12)
    if is_hovered:
        rect = rect.move(0, -2)
        color = mix(color, (255, 255, 255), 0.3)
    draw_box(screen, rect, color, 12, mix(color, DARK, 0.3), 2)
    return rect

def make_coin():
    def paint(surface):
        center = surface.get_rect().center
        radius = COIN_RADIUS * SCALE
        pygame.draw.circle(surface, mix(GOLD, DARK, 0.6), center, radius)
        pygame.draw.circle(surface, GOLD, center, radius - 4)
        pygame.draw.circle(surface, mix(GOLD, DARK, 0.25), center, radius * 0.68, 4)
        pygame.draw.circle(surface, mix(GOLD, (255, 255, 255), 0.6), (center[0] - 11, center[1] - 12), 6)
    return smooth((COIN_RADIUS * 2, COIN_RADIUS * 2), paint)
