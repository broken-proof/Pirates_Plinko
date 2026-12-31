#Card pictures: the custom image if there is one, otherwise a simple drawing
import math
from functools import lru_cache
import pygame

from config import *
from backend.game import card_name
from backend.player import Card
from frontend.assets import load_card_image
from frontend.card_info import CARD_INFO
from frontend.shapes import draw_box
from frontend.text import draw_text

def draw_coin(screen, x, y, radius=30):
    pygame.draw.circle(screen, GOLD, (x, y), radius)
    pygame.draw.circle(screen, DARK, (x, y), radius, 3)

def draw_flag(screen, x, y, height=80):
    pygame.draw.line(screen, CREAM, (x, y), (x, y - height), 4)
    pygame.draw.polygon(screen, FLAG, [(x, y - height), (x + 32, y - height + 14), (x, y - height + 28)])

#Small card for a player's hand: the picture with its name along the bottom
#Cards are saved, so each one is only painted once per size
@lru_cache(maxsize=None)
def make_small_card(card, size):
    color = BUFF if CARD_INFO[card].kind == "buff" else NERF
    small = pygame.Surface(size, pygame.SRCALPHA)
    rect = small.get_rect()
    draw_box(small, rect, color, 10)

    # Painted at full size first, so the simple drawings shrink properly too
    picture = pygame.Surface((280, 170), pygame.SRCALPHA)
    draw_card_art(picture, card, picture.get_rect())
    small.blit(pygame.transform.smoothscale(picture, rect.inflate(-6, -6).size), (3, 3))

    strip = pygame.Rect(0, 0, rect.width, 26 if rect.height > 80 else 19)
    strip.bottom = rect.bottom
    draw_box(small, strip, color, 9)
    draw_text(small, card_name(card), 16 if rect.height > 80 else 12, CREAM, center=strip.center, max_width=rect.width - 10)
    return small

#Draws around the middle of the rectangle
def draw_card_art(screen, card, rect):
    image = load_card_image(card, rect.size)
    if image:
        screen.blit(image, rect)
        return

    # Light sea for buffs, dark night for nerfs
    pygame.draw.rect(screen, SEA if CARD_INFO[card].kind == "buff" else NIGHT, rect, border_radius=8)
    x, y = rect.center

    match card:
        case Card.SAFETY_NET:
            for i in range(-3, 4):
                pygame.draw.line(screen, CREAM, (x + i * 22, y - 30), (x + i * 14, y + 45), 3)
            for i in range(4):
                width = 66 - i * 8
                pygame.draw.line(screen, CREAM, (x - width, y - 30 + i * 25), (x + width, y - 30 + i * 25), 3)

        case Card.FOURTH_FLAG:
            for i in range(4):
                draw_flag(screen, x - 90 + i * 50, y + 40)

        case Card.ARMOURED_SHIP:
            pygame.draw.line(screen, DARK, (x, y + 20), (x, y - 60), 5)
            pygame.draw.polygon(screen, CREAM, [(x + 6, y - 55), (x + 60, y + 5), (x + 6, y + 5)])
            pygame.draw.polygon(screen, WOOD, [(x - 85, y + 15), (x + 85, y + 15), (x + 55, y + 58), (x - 55, y + 58)])
            for i in range(-2, 3):
                pygame.draw.circle(screen, MUTED, (x + i * 26, y + 34), 9)

        case Card.RUM:
            pygame.draw.rect(screen, WOOD, (x - 28, y - 20, 56, 80), border_radius=12)
            pygame.draw.rect(screen, WOOD, (x - 10, y - 58, 20, 45))
            pygame.draw.rect(screen, GOLD, (x - 12, y - 66, 24, 12))
            pygame.draw.rect(screen, CREAM, (x - 28, y + 5, 56, 30))

        case Card.DOUBLE_COIN:
            draw_coin(screen, x - 24, y - 8, 36)
            draw_coin(screen, x + 24, y + 12, 36)

        case Card.SECOND_CHANCE:
            draw_coin(screen, x, y, 26)
            pygame.draw.arc(screen, CREAM, (x - 52, y - 52, 104, 104), 0.6, 5.4, 6)
            pygame.draw.polygon(screen, CREAM, [(x + 26, y - 40), (x + 58, y - 42), (x + 48, y - 12)])

        case Card.BARNACLES:
            for dx, dy, radius in [(-48, 18, 22), (-8, 26, 28), (38, 16, 24), (-24, -18, 20), (18, -20, 22)]:
                pygame.draw.circle(screen, MUTED, (x + dx, y + dy), radius)
                pygame.draw.circle(screen, DARK, (x + dx, y + dy), radius // 3)

        case Card.CHOP_CHOP:
            pygame.draw.line(screen, CREAM, (x - 35, y + 55), (x - 35, y + 10), 5)
            draw_flag(screen, x - 20, y - 5, 55)
            pygame.draw.line(screen, WOOD, (x + 70, y + 50), (x + 25, y - 5), 8)
            pygame.draw.polygon(screen, MUTED, [(x + 38, y - 22), (x + 12, y + 2), (x + 5, y - 25)])

        case Card.CURRENT:
            for row in range(3):
                wave = [(x - 90 + i * 5, y - 35 + row * 35 + 9 * math.sin(i * 0.6)) for i in range(33)]
                pygame.draw.lines(screen, CREAM, False, wave, 5)
                end_x, end_y = wave[-1]
                pygame.draw.polygon(screen, CREAM, [(end_x, end_y - 12), (end_x + 20, end_y), (end_x, end_y + 12)])

        case Card.LIGHTNING_STRIKE:
            pygame.draw.polygon(screen, GOLD, [(x + 12, y - 68), (x - 34, y + 8), (x - 4, y + 8),
                                               (x - 16, y + 66), (x + 36, y - 16), (x + 4, y - 16)])

        case Card.HIJACK:
            draw_coin(screen, x, y, 34)
            for side in (-1, 1):
                pygame.draw.line(screen, CREAM, (x - side * 70, y + 55), (x + side * 60, y - 55), 7)
                pygame.draw.line(screen, WOOD, (x - side * 70, y + 28), (x - side * 40, y + 55), 7)

        case Card.WHIRLPOOL:
            spiral = [(x + i * 0.75 * math.cos(i * 0.22), y + i * 0.6 * math.sin(i * 0.22)) for i in range(110)]
            pygame.draw.lines(screen, CREAM, False, spiral, 5)
