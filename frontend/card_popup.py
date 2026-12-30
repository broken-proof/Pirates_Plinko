import pygame

from config import *
from backend.game import card_name
from frontend.card_art import draw_card_art
from frontend.card_info import CARD_INFO
from frontend.text import draw_text

#Large card shown over the game when a player clicks "?"
class CardPopup:
    def __init__(self):
        self.rect = pygame.Rect(0, 0, 340, 480)
        self.rect.center = (WINDOW_SIZE[0] // 2, WINDOW_SIZE[1] // 2)
        self.art_rect = pygame.Rect(self.rect.x + 30, self.rect.y + 96, 280, 170)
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
        pygame.draw.rect(screen, CREAM, self.rect, border_radius=18)
        pygame.draw.rect(screen, color, self.rect, 10, border_radius=18)

        draw_text(screen, card_name(card), 40, DARK, center=(x, self.rect.y + 44))
        draw_text(screen, f"{info.tier} {info.kind}", 24, color, center=(x, self.rect.y + 74))
        draw_card_art(screen, card, self.art_rect)
        draw_text(screen, info.effect, 28, DARK, top=(x, self.rect.y + 288), wrap=280)
        pygame.draw.line(screen, MUTED, (x - 60, self.rect.y + 390), (x + 60, self.rect.y + 390), 2)
        draw_text(screen, info.line, 23, BOARD, top=(x, self.rect.y + 406), wrap=280, italic=True)

        pygame.draw.circle(screen, color, self.close_rect.center, 20)
        draw_text(screen, "X", 28, CREAM, center=self.close_rect.center)
