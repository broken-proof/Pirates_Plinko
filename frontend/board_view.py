import pygame

from config import *
from backend.game import card_name
from frontend.text import draw_text, get_font

BARREL_LABELS = ["Legendary", "Rare", "Common", "Gold", "Gold", "Gold", "Common", "Rare", "Legendary"]
CHANCES = [1, 4, 6, 4, 1] # Out of 16, for the 5 barrels a spot can reach

#Draws the board and says which part was clicked
class BoardView:
    def __init__(self, board):
        self.board = board
        self.rect = pygame.Rect(BOARD_RECT)
        self.spot_rects = {n: pygame.Rect(self.spot_x(n) - 24, SPOT_Y - 24, 48, 48) for n in range(1, 6)}
        self.barrel_rects = {n: pygame.Rect(self.barrel_x(n) - 36, BARREL_TOP, 72, 120) for n in range(1, 10)}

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

    #Barrels a coin can land in from this spot
    def reachable(self, spot):
        return range(spot, spot + 5) if spot else range(1, 10)

    #Coins is a list of positions
    #Open spots and barrels are the ones worth clicking right now
    def draw(self, screen, spot, flags, coins, open_spots, open_barrels):
        pygame.draw.rect(screen, BOARD, self.rect, border_radius=16)

        for number, rect in self.spot_rects.items():
            pygame.draw.circle(screen, GOLD if number == spot else PANEL, rect.center, 24)
            draw_text(screen, number, 30, DARK if number == spot else CREAM, center=rect.center)
            if number in open_spots:
                pygame.draw.circle(screen, GOLD, rect.center, 27, 3)

        self.draw_pegs(screen)
        for barrel in self.board.barrels:
            self.draw_barrel(screen, barrel, barrel.number in self.reachable(spot))
            if barrel.number in open_barrels:
                pygame.draw.rect(screen, GOLD, self.barrel_rects[barrel.number], 3, border_radius=10)
            self.draw_flags(screen, barrel.number, flags.count(barrel.number))

        if spot:
            for number, chance in zip(self.reachable(spot), CHANCES):
                draw_text(screen, f"{chance}/16", 22, CREAM, center=(self.barrel_x(number), CHANCE_Y))

        for position in coins:
            pygame.draw.circle(screen, GOLD, position, COIN_RADIUS)
            pygame.draw.circle(screen, DARK, position, COIN_RADIUS, 2)

    #Each row is half a barrel wider on both sides
    def draw_pegs(self, screen):
        for row in range(4):
            for i in range(5 + row):
                x = self.barrel_x(3) + (i - row / 2) * BARREL_SPACING
                pygame.draw.circle(screen, CREAM, (x, PEG_TOP + row * PEG_GAP), PEG_RADIUS)

    #Barrels the coin can't reach are faded
    def draw_barrel(self, screen, barrel, is_reachable):
        rect = self.barrel_rects[barrel.number]
        color = PANEL
        if barrel.cards:
            color = BUFF if barrel.number < 5 else NERF
        text_color = CREAM
        if not is_reachable:
            color = pygame.Color(color).lerp(BOARD, 0.65)
            text_color = MUTED
        pygame.draw.rect(screen, color, rect, border_radius=10)
        draw_text(screen, barrel.number, 20, text_color, center=(rect.centerx, rect.top + 14))
        draw_text(screen, barrel.gold, 36, text_color, center=(rect.centerx, rect.top + 42))
        draw_text(screen, BARREL_LABELS[barrel.number - 1], 18, text_color, center=(rect.centerx, rect.top + 70))

    #Box above a barrel with what it pays right now
    def draw_barrel_info(self, screen, number, flag_count, multiplier):
        barrel = self.board.barrels[number - 1]
        lines = [f"Barrel {number}", f"{barrel.gold} gold x {multiplier} = {int(barrel.gold * multiplier)} coins"]
        if barrel.cards:
            names = " or ".join(card_name(card) for card in barrel.cards)
            lines.append(f"{'2 cards' if flag_count else '1 card'}: {names}")
            if not flag_count:
                lines.append("Flag it to win 2 cards")

        width = max(get_font(22).size(line)[0] for line in lines) + 28
        box = pygame.Rect(0, 0, width, len(lines) * 22 + 16)
        box.midbottom = (self.barrel_x(number), CHANCE_Y - 14)
        box.clamp_ip(self.rect.inflate(-20, 0))
        pygame.draw.rect(screen, DARK, box, border_radius=8)
        pygame.draw.rect(screen, GOLD, box, 2, border_radius=8)
        for i, line in enumerate(lines):
            draw_text(screen, line, 22, GOLD if i == 0 else CREAM, left=(box.x + 14, box.y + 19 + i * 22))

    #Flags stand on top of the barrel
    def draw_flags(self, screen, number, amount):
        for i in range(amount):
            x = self.barrel_x(number) + (i - (amount - 1) / 2) * 17 - 5
            pygame.draw.line(screen, CREAM, (x, BARREL_TOP), (x, BARREL_TOP - 30), 2)
            pygame.draw.polygon(screen, FLAG, [(x, BARREL_TOP - 30), (x + 13, BARREL_TOP - 23), (x, BARREL_TOP - 16)])
