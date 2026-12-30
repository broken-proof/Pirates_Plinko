import pygame

from config import *
from frontend.text import draw_text

BARREL_LABELS = ["Legendary", "Rare", "Common", "Gold", "Gold", "Gold", "Common", "Rare", "Legendary"]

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

    #Coins is a list of positions
    def draw(self, screen, spot, flags, coins):
        pygame.draw.rect(screen, BOARD, self.rect, border_radius=16)

        for number, rect in self.spot_rects.items():
            pygame.draw.circle(screen, GOLD if number == spot else PANEL, rect.center, 24)
            draw_text(screen, number, 30, DARK if number == spot else CREAM, center=rect.center)

        self.draw_pegs(screen)
        for barrel in self.board.barrels:
            self.draw_barrel(screen, barrel)
            self.draw_flags(screen, barrel.number, flags.count(barrel.number))

        for position in coins:
            pygame.draw.circle(screen, GOLD, position, COIN_RADIUS)
            pygame.draw.circle(screen, DARK, position, COIN_RADIUS, 2)

    #Each row is half a barrel wider on both sides
    def draw_pegs(self, screen):
        for row in range(4):
            for i in range(5 + row):
                x = self.barrel_x(3) + (i - row / 2) * BARREL_SPACING
                pygame.draw.circle(screen, CREAM, (x, PEG_TOP + row * PEG_GAP), PEG_RADIUS)

    def draw_barrel(self, screen, barrel):
        rect = self.barrel_rects[barrel.number]
        color = PANEL
        if barrel.cards:
            color = BUFF if barrel.number < 5 else NERF
        pygame.draw.rect(screen, color, rect, border_radius=10)
        draw_text(screen, barrel.number, 20, CREAM, center=(rect.centerx, rect.top + 14))
        draw_text(screen, barrel.gold, 36, CREAM, center=(rect.centerx, rect.top + 42))
        draw_text(screen, BARREL_LABELS[barrel.number - 1], 18, CREAM, center=(rect.centerx, rect.top + 70))

    #Flags stand on top of the barrel
    def draw_flags(self, screen, number, amount):
        for i in range(amount):
            x = self.barrel_x(number) + (i - (amount - 1) / 2) * 17 - 5
            pygame.draw.line(screen, CREAM, (x, BARREL_TOP), (x, BARREL_TOP - 30), 2)
            pygame.draw.polygon(screen, FLAG, [(x, BARREL_TOP - 30), (x + 13, BARREL_TOP - 23), (x, BARREL_TOP - 16)])
