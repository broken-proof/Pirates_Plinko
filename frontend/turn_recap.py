import pygame

from config import *
from backend.game import card_name
from frontend.card_info import CARD_INFO
from frontend.shapes import draw_box, draw_button, make_coin
from frontend.text import draw_text, get_font

LINE_TIME = 0.4 # Seconds between lines
LINE_HEIGHT = 24

#Parchment that shows how the turn's coins were worked out, one line at a time
class TurnRecap:
    def __init__(self, game):
        self.result = game.result
        self.dropper = game.player_name(game.dropper)
        self.nerfer = game.player_name(game.nerfer)
        self.time = -0.4 # Short wait so players see where the coin landed
        self.coin = make_coin()

        height = 46 + len(self.result.steps) * LINE_HEIGHT + 44 + 54
        if self.result.cards:
            height += 34
        if self.was_robbed():
            height += 30
        self.rect = pygame.Rect(0, 94, 560, height)
        self.rect.centerx = WINDOW_SIZE[0] // 2
        self.continue_rect = pygame.Rect(self.rect.centerx - 70, self.rect.bottom - 52, 140, 36)

    def was_robbed(self):
        return self.result.stolen_coins > 0 or len(self.result.stolen_cards) > 0

    def update(self, dt):
        self.time += dt

    #The total comes after every line
    def is_done(self):
        return self.time >= len(self.result.steps) * LINE_TIME

    def finish(self):
        self.time = len(self.result.steps) * LINE_TIME

    def draw(self, screen, mouse):
        if self.time < 0:
            return

        left, right = self.rect.x + 36, self.rect.right - 36
        draw_box(screen, self.rect, PARCHMENT, 16, BRASS, 3, shadow=True)
        draw_text(screen, f"{self.dropper}'s drop", 30, DARK, center=(self.rect.centerx, self.rect.y + 26), title=True)

        y = self.rect.y + 58
        for step in self.result.steps[:int(self.time / LINE_TIME) + 1]:
            draw_text(screen, step.label, 17, DARK, left=(left, y))
            if step.coins:
                color = BUFF if step.coins > 0 else NERF
                self.draw_right(screen, f"{step.coins:+}", 18, color, right, y)
            y += LINE_HEIGHT

        if self.is_done():
            self.draw_total(screen, left, right, self.rect.y + 58 + len(self.result.steps) * LINE_HEIGHT)
            button = draw_button(screen, self.continue_rect, mouse is not None and self.continue_rect.collidepoint(mouse), True)
            draw_text(screen, "Continue", 18, DARK, center=button.center)

    def draw_right(self, screen, text, size, color, right, y):
        draw_text(screen, text, size, color, left=(right - get_font(size).size(text)[0], y))

    def draw_total(self, screen, left, right, y):
        pygame.draw.line(screen, BRASS, (left, y - 8), (right, y - 8), 2)
        y += 12
        draw_text(screen, f"{self.dropper} gets", 22, DARK, left=(left, y))
        self.draw_right(screen, str(self.result.coins), 26, DARK, right - 32, y)
        screen.blit(self.coin, self.coin.get_rect(center=(right - 13, y)))
        y += 34

        if self.result.cards:
            x = left
            for card in self.result.cards:
                x = self.draw_small_card(screen, card, x, y)
            y += 34

        if self.was_robbed():
            loot = [f"{self.result.stolen_coins} coins"] + [card_name(card) for card in self.result.stolen_cards]
            draw_text(screen, f"{self.nerfer} steals {' and '.join(loot)}", 18, NERF, left=(left, y))

    #Returns where the next card starts
    def draw_small_card(self, screen, card, x, y):
        name = card_name(card)
        rect = pygame.Rect(x, y - 13, get_font(14).size(name)[0] + 20, 26)
        draw_box(screen, rect, BUFF if CARD_INFO[card].kind == "buff" else NERF, 7)
        draw_text(screen, name, 14, CREAM, center=rect.center)
        return rect.right + 8
