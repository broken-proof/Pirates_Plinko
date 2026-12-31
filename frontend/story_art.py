#Placeholder pictures for the story, to be replaced by custom images later
import math
import pygame

from config import *
from frontend.shapes import SCALE, big, mix, smooth

ART_SIZE = (560, 210)

def paint_waves(surface, top):
    for row in range(3):
        wave = [big(x, top + row * 18 + 4 * math.sin(x / 22 + row * 2)) for x in range(0, 570, 6)]
        pygame.draw.polygon(surface, mix(SEA, NIGHT, 0.1 + row * 0.22), wave + [big(570, 210), big(0, 210)])

def paint_ship(surface, x, y):
    pygame.draw.line(surface, WOOD_DARK, big(x, y), big(x, y - 92), 15)
    pygame.draw.polygon(surface, PARCHMENT, [big(x + 6, y - 86), big(x + 62, y - 18), big(x + 6, y - 18)])
    pygame.draw.polygon(surface, mix(PARCHMENT, DARK, 0.15), [big(x - 6, y - 74), big(x - 46, y - 18), big(x - 6, y - 18)])
    pygame.draw.polygon(surface, FLAG, [big(x, y - 104), big(x + 24, y - 97), big(x, y - 90)])
    pygame.draw.polygon(surface, WOOD, [big(x - 78, y - 8), big(x + 82, y - 8), big(x + 56, y + 30), big(x - 56, y + 30)])
    for i in range(-2, 3):
        pygame.draw.circle(surface, LANTERN, big(x + i * 22, y + 8), 5 * SCALE)

#By day: a ship and a kraken
def paint_monsters(surface):
    # Sky gets warmer towards the sea
    for y in range(0, 160, 4):
        pygame.draw.rect(surface, mix((140, 196, 200), (247, 214, 176), y / 160), big(0, y, 560, 4))
    pygame.draw.circle(surface, (255, 236, 180), big(500, 44), 22 * SCALE)
    for x, y in [(70, 40), (300, 28)]:
        for dx, dy, radius in [(-20, 4, 11), (0, 0, 16), (21, 4, 12)]:
            pygame.draw.circle(surface, CREAM, big(x + dx, y + dy), radius * SCALE)
    paint_waves(surface, 150)
    paint_ship(surface, 180, 142)
    color = mix(NERF, NIGHT, 0.3)
    for base, height, lean in [(330, 100, -34), (392, 132, 26), (458, 86, 36)]:
        for i in range(41):
            t = i / 40
            x = base + lean * t * t + 14 * math.sin(t * 5)
            y = 172 - height * t
            pygame.draw.circle(surface, color, big(x, y), (15 - 11 * t) * SCALE)
            if i % 7 == 3 and t < 0.85:
                pygame.draw.circle(surface, mix(color, CREAM, 0.45), big(x - 4, y), (4 - 2 * t) * SCALE)
    paint_waves(surface, 160)

#By night: gold and a lantern on the table
def paint_table(surface):
    surface.fill(WALL)
    for r in range(150, 0, -5):
        pygame.draw.circle(surface, mix(LANTERN, WALL, 0.45 + 0.55 * r / 150), big(280, 96), r * SCALE)
    pygame.draw.rect(surface, WOOD, big(0, 160, 560, 50))
    pygame.draw.rect(surface, WOOD_LIGHT, big(0, 158, 560, 6))
    metal = mix(BRASS, DARK, 0.35)
    pygame.draw.circle(surface, metal, big(280, 52), 12 * SCALE, 9)
    pygame.draw.polygon(surface, metal, [big(256, 76), big(304, 76), big(294, 60), big(266, 60)])
    pygame.draw.rect(surface, (255, 214, 130), big(254, 76, 52, 72))
    pygame.draw.ellipse(surface, (255, 248, 222), big(268, 94, 24, 44))
    for x in (254, 280, 306):
        pygame.draw.line(surface, metal, big(x, 76), big(x, 148), 9)
    pygame.draw.rect(surface, metal, big(246, 146, 68, 14), border_radius=9)
    for x, amount in [(110, 3), (142, 5), (174, 2), (390, 2), (422, 4), (454, 3)]:
        for i in range(amount):
            pygame.draw.ellipse(surface, mix(GOLD, DARK, 0.5), big(x - 16, 148 - i * 8, 32, 14))
            pygame.draw.ellipse(surface, GOLD, big(x - 15, 147 - i * 8, 30, 11))

#The game: pegs, barrels and a coin
def paint_plinko(surface):
    surface.fill(WOOD)
    for y in (52, 104, 156):
        pygame.draw.line(surface, mix(WOOD, DARK, 0.4), big(0, y), big(560, y), 5)
    for row in range(3):
        for i in range(6 + row):
            pygame.draw.circle(surface, mix(GOLD, CREAM, 0.4), big(280 + (i - (5 + row) / 2) * 58, 42 + row * 38), 6 * SCALE)
    for i in range(9):
        color = BUFF if i < 3 else NERF if i > 5 else WOOD_LIGHT
        pygame.draw.rect(surface, DARK, big(24 + i * 58, 158, 48, 60), border_radius=18)
        pygame.draw.rect(surface, color, big(26 + i * 58, 160, 44, 60), border_radius=16)
    for x, y, shade in [(222, 34, 0.55), (250, 58, 0.35), (262, 78, 0.15)]:
        pygame.draw.circle(surface, mix(GOLD, WOOD, shade), big(x, y), 11 * SCALE)
    pygame.draw.circle(surface, mix(GOLD, DARK, 0.6), big(280, 92), 16 * SCALE)
    pygame.draw.circle(surface, GOLD, big(280, 92), 14 * SCALE)

def make_story_art():
    return [smooth(ART_SIZE, paint) for paint in (paint_monsters, paint_table, paint_plinko)]
