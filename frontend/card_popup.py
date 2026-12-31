import pygame

from config import *
from backend.game import card_name
from frontend.card_art import draw_card_art
from frontend.card_info import CARD_INFO
from frontend.shapes import draw_box, mix
from frontend.text import draw_text

#Large card shown over the game when a player clicks "?"
class CardPopup:
    def __init__(self):
        self.rect = pygame.Rect(0, 0, 420, 590)
        self.rect.center = (WINDOW_SIZE[0] // 2, WINDOW_SIZE[1] // 2)
        self.art_rect = pygame.Rect(self.rect.x + 30, self.rect.y + 94, 360, 219)
        self.close_rect = pygame.Rect(self.rect.right - 20, self.rect.top - 20, 40, 40)
        # Darkens the game behind the card
        self.shade = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        self.shade.fill((0, 0, 0, 150))

    #True if the click should close the card
    def closes(self, pos):
        return self.close_rect.collidepoint(pos) or not self.rect.collidepoint(pos)

    def draw(self, screen, card):
        info = CARD_INFO[card]
        color = BUFF if info.kind == "buff" else NERF
        x = self.rect.centerx

        screen.blit(self.shade, (0, 0))
        draw_box(screen, self.rect, color, 20, mix(color, DARK, 0.4), 2, shadow=True)
        draw_box(screen, self.rect.inflate(-20, -20), mix(PARCHMENT, color, CARD_TINT), 12)

        draw_text(screen, card_name(card), 46, DARK, center=(x, self.rect.y + 44), title=True)
        draw_text(screen, f"{info.tier} {info.kind}", 16, color, center=(x, self.rect.y + 76))
        draw_card_art(screen, card, self.art_rect)
        draw_text(screen, info.effect, 19, DARK, top=(x, self.rect.y + 330), wrap=350)
        pygame.draw.line(screen, BRASS, (x - 80, self.rect.y + 448), (x + 80, self.rect.y + 448), 2)
        draw_text(screen, info.line, 17, mix(WOOD, DARK, 0.3), top=(x, self.rect.y + 466), wrap=340, italic=True)

        draw_box(screen, self.close_rect, color, 20, mix(color, DARK, 0.4), 2)
        draw_text(screen, "X", 19, CREAM, center=self.close_rect.center)
