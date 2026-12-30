import math
import pygame

from config import *
from backend.game import card_name
from frontend.cabin import draw_planks
from frontend.shapes import SCALE, big, draw_box, make_coin, mix, smooth
from frontend.text import draw_text, get_font

BARREL_LABELS = ["Legendary", "Rare", "Common", "Gold", "Gold", "Gold", "Common", "Rare", "Legendary"]
CHANCES = [1, 4, 6, 4, 1] # Out of 16, for the 5 barrels a spot can reach
BARREL_SIZE = (72, 120)

#---- Pictures, painted once at the start ----

#Barrel for gold
def make_barrel():
    def paint(surface):
        # Wider in the middle
        def half_width(y):
            return 29 + 6 * math.sin(math.pi * y / 120)

        def band(top, bottom, color, extra=0):
            heights = [top + (bottom - top) * i / 12 for i in range(13)]
            left = [big(36 - half_width(y) - extra, y) for y in heights]
            right = [big(36 + half_width(y) + extra, y) for y in reversed(heights)]
            pygame.draw.polygon(surface, color, left + right)

        band(1, 119, mix(WOOD, DARK, 0.6), 1)
        band(3, 117, WOOD_LIGHT, -1)
        for offset in (-0.6, -0.2, 0.2, 0.6):
            stave = [big(36 + offset * half_width(y), y) for y in range(3, 118, 6)]
            pygame.draw.lines(surface, mix(WOOD_LIGHT, DARK, 0.22), False, stave, 3)
        for y in (24, 84):
            band(y, y + 6, mix(BRASS, DARK, 0.3), 0)
    return smooth(BARREL_SIZE, paint)

#Chest for cards
def make_chest(color):
    def paint(surface):
        edge = mix(color, DARK, 0.6)
        pygame.draw.rect(surface, edge, big(0, 24, 72, 95), border_radius=6 * SCALE)
        pygame.draw.rect(surface, color, big(2, 28, 68, 89), border_radius=5 * SCALE)
        # Lid
        pygame.draw.rect(surface, edge, big(0, 1, 72, 30), border_top_left_radius=18 * SCALE, border_top_right_radius=18 * SCALE)
        pygame.draw.rect(surface, mix(color, (255, 255, 255), 0.12), big(2, 3, 68, 24), border_top_left_radius=16 * SCALE, border_top_right_radius=16 * SCALE)
        # Metal edges and lock
        pygame.draw.rect(surface, BRASS, big(2, 26, 68, 4))
        for x in (2, 66):
            pygame.draw.rect(surface, BRASS, big(x, 30, 4, 86))
        pygame.draw.rect(surface, GOLD, big(31, 24, 10, 11), border_radius=6)
        pygame.draw.circle(surface, DARK, big(36, 29), 5)
    return smooth(BARREL_SIZE, paint)

def make_spot(is_chosen):
    def paint(surface):
        center = big(26, 26)
        pygame.draw.circle(surface, mix(BRASS, DARK, 0.5), center, 26 * SCALE)
        pygame.draw.circle(surface, BRASS, center, 25 * SCALE)
        pygame.draw.circle(surface, GOLD if is_chosen else DARK, center, 20 * SCALE)
    return smooth((52, 52), paint)

#Sway moves the tip of the flag up and down
def make_flag(sway):
    def paint(surface):
        pygame.draw.line(surface, CREAM, big(2, 1), big(2, 32), 6)
        pygame.draw.polygon(surface, FLAG, [big(3, 2), big(10, 5 - sway), big(17, 8 + sway), big(10, 12 - sway), big(3, 15)])
    return smooth((18, 32), paint)

def make_peg():
    def paint(surface):
        pygame.draw.circle(surface, mix(BRASS, DARK, 0.6), big(8, 8), 7 * SCALE)
        pygame.draw.circle(surface, mix(GOLD, CREAM, 0.4), big(8, 8), PEG_RADIUS * SCALE)
        pygame.draw.circle(surface, (255, 252, 236), big(6, 6), 5)
    return smooth((16, 16), paint)


#Draws the board and says which part was clicked
class BoardView:
    def __init__(self, board):
        self.board = board
        self.rect = pygame.Rect(BOARD_RECT)
        self.spot_rects = {n: pygame.Rect(self.spot_x(n) - 24, SPOT_Y - 24, 48, 48) for n in range(1, 6)}
        self.barrel_rects = {n: pygame.Rect((self.barrel_x(n) - 36, BARREL_TOP), BARREL_SIZE) for n in range(1, 10)}

        self.coin = make_coin()
        self.flags = [make_flag(1.6 * math.sin(i * math.pi / 4)) for i in range(8)]
        self.time = 0
        self.spot = make_spot(False)
        self.chosen_spot = make_spot(True)
        self.gold_barrel = make_barrel()
        self.buff_chest = make_chest(BUFF)
        self.nerf_chest = make_chest(NERF)
        self.background = self.make_background()

    def barrel_x(self, number):
        return self.rect.centerx + (number - 5) * BARREL_SPACING

    #A spot is above the middle of the 5 barrels it can reach
    def spot_x(self, spot):
        return self.barrel_x(spot + 2)

    def spot_at(self, pos):
        for number, rect in self.spot_rects.items():
            if rect.collidepoint(pos):
                return number
        return None

    def barrel_at(self, pos):
        for number, rect in self.barrel_rects.items():
            if rect.collidepoint(pos):
                return number
        return None

    #Points a coin passes through: drop spot, a peg in each row, barrel
    #Shift moves where it rests, so two coins fit in one barrel
    def coin_path(self, spot, bounces, shift=0):
        x = self.spot_x(spot)
        points = [(x, SPOT_Y)]
        for row, bounce in enumerate(bounces):
            # Rests on top of the peg
            points.append((x, PEG_TOP + row * PEG_GAP - PEG_RADIUS - COIN_RADIUS))
            x += BARREL_SPACING / 2 if bounce == 1 else -BARREL_SPACING / 2
        points.append((x + shift, BARREL_TOP + 100))
        return points

    def update(self, dt):
        self.time += dt

    #Barrels a coin can land in from this spot
    def reachable(self, spot):
        return range(spot, spot + 5) if spot else range(1, 10)

    #Frame, planks and pegs, which never change
    def make_background(self):
        surface = pygame.Surface((self.rect.width, self.rect.height + 10), pygame.SRCALPHA)
        rect = pygame.Rect((0, 0), self.rect.size)
        draw_box(surface, rect, WOOD_DARK, 18, mix(WOOD_DARK, (0, 0, 0), 0.35), 2, shadow=True)
        inside = rect.inflate(-24, -24)
        draw_planks(surface, inside, WOOD, 57, 2)
        pygame.draw.rect(surface, mix(WOOD, (0, 0, 0), 0.5), inside, 3)
        for corner in (rect.inflate(-13, -13).topleft, rect.inflate(-13, -13).topright,
                       rect.inflate(-13, -13).bottomleft, rect.inflate(-13, -13).bottomright):
            pygame.draw.circle(surface, BRASS, corner, 4)

        # Each row of pegs is half a barrel wider on both sides
        peg = make_peg()
        for row in range(4):
            for i in range(5 + row):
                x = self.barrel_x(3) + (i - row / 2) * BARREL_SPACING - self.rect.x
                surface.blit(peg, peg.get_rect(center=(x, PEG_TOP + row * PEG_GAP - self.rect.y)))
        return surface

    #Coins is a list of positions
    #Open spots and barrels are the ones worth clicking right now
    def draw(self, screen, spot, flags, coins, open_spots, open_barrels):
        screen.blit(self.background, self.rect)

        for number, rect in self.spot_rects.items():
            image = self.chosen_spot if number == spot else self.spot
            screen.blit(image, image.get_rect(center=rect.center))
            draw_text(screen, number, 24, DARK if number == spot else CREAM, center=rect.center)
            if number in open_spots:
                draw_box(screen, rect.inflate(12, 12), None, 30, GOLD, 3)

        for barrel in self.board.barrels:
            self.draw_barrel(screen, barrel, barrel.number in self.reachable(spot))
            if barrel.number in open_barrels:
                draw_box(screen, self.barrel_rects[barrel.number].inflate(6, 6), None, 14, GOLD, 3)
            self.draw_flags(screen, barrel.number, flags.count(barrel.number))

        if spot:
            for number, chance in zip(self.reachable(spot), CHANCES):
                draw_text(screen, f"{chance}/16", 16, CREAM, center=(self.barrel_x(number), CHANCE_Y))

        for position in coins:
            screen.blit(self.coin, self.coin.get_rect(center=position))

    #Barrels the coin can't reach are faded
    def draw_barrel(self, screen, barrel, is_reachable):
        rect = self.barrel_rects[barrel.number]
        image = self.gold_barrel
        if barrel.cards:
            image = self.buff_chest if barrel.number < 5 else self.nerf_chest
        image.set_alpha(255 if is_reachable else 80)
        screen.blit(image, rect)

        color = CREAM if is_reachable else MUTED
        draw_text(screen, barrel.number, 14, color, center=(rect.centerx, rect.top + 14))
        draw_text(screen, barrel.gold, 28, color, center=(rect.centerx, rect.top + 50))
        draw_text(screen, BARREL_LABELS[barrel.number - 1], 11, color, center=(rect.centerx, rect.top + 74))

    #Box above a barrel with what it pays right now
    def draw_barrel_info(self, screen, number, flag_count, multiplier):
        barrel = self.board.barrels[number - 1]
        lines = [f"Barrel {number}", f"{barrel.gold} gold x {multiplier} = {int(barrel.gold * multiplier)} coins"]
        if barrel.cards:
            names = " or ".join(card_name(card) for card in barrel.cards)
            lines.append(f"{'2 cards' if flag_count else '1 card'}: {names}")
            if not flag_count:
                lines.append("Flag it to win 2 cards")

        width = max(get_font(16).size(line)[0] for line in lines) + 32
        box = pygame.Rect(0, 0, width, len(lines) * 23 + 18)
        box.midbottom = (self.barrel_x(number), CHANCE_Y - 14)
        box.clamp_ip(self.rect.inflate(-30, 0))
        draw_box(screen, box, PARCHMENT, 10, BRASS, 2, shadow=True)
        for i, line in enumerate(lines):
            draw_text(screen, line, 16, NERF if i == 0 else DARK, left=(box.x + 16, box.y + 20 + i * 23))

    #Flags stand on top of the barrel
    def draw_flags(self, screen, number, amount):
        for i in range(amount):
            x = self.barrel_x(number) + (i - (amount - 1) / 2) * 17 - 5
            image = self.flags[int(self.time * 7 + number * 3 + i) % 8]
            screen.blit(image, image.get_rect(bottomleft=(x, BARREL_TOP + 3)))
