import pygame

from config import *
from backend.game import Phase, TOTAL_TURNS, card_name
from frontend.text import draw_text

#Draws everything around the board: players, cards, messages and buttons
class Hud:
    def __init__(self):
        self.panels = [pygame.Rect(rect) for rect in PANEL_RECTS]

    #One rectangle for every card held, buffs first
    def card_rects(self, player, panel):
        cards = []
        for hand in (player.buffs, player.nerfs):
            for card, amount in hand.items():
                cards += [card] * amount
        return [(card, pygame.Rect(panel.x + 14, panel.y + 125 + i * 54, panel.width - 28, 46))
                for i, card in enumerate(cards)]

    #Returns the clicked card if it belongs to this player
    def card_at(self, pos, game, player):
        panel = self.panels[0] if player is game.player1 else self.panels[1]
        for card, rect in self.card_rects(player, panel):
            if rect.collidepoint(pos):
                return card
        return None

    #Lines the buttons up in the middle
    def button_rects(self, labels):
        left = WINDOW_SIZE[0] // 2 - (len(labels) * 150 - 10) // 2
        return [(label, pygame.Rect(left + i * 150, BUTTON_Y, 140, 40)) for i, label in enumerate(labels)]

    def button_at(self, pos, labels):
        for label, rect in self.button_rects(labels):
            if rect.collidepoint(pos):
                return label
        return None

    def draw(self, screen, game, active, prompt, labels, messages):
        center = WINDOW_SIZE[0] // 2
        turn = min(game.turns_played + 1, TOTAL_TURNS)
        draw_text(screen, f"Turn {turn} of {TOTAL_TURNS}", 22, MUTED, center=(center, 20))
        draw_text(screen, prompt, 34, CREAM, center=(center, 52))

        for player, panel in zip((game.player1, game.player2), self.panels):
            self.draw_player(screen, game, player, panel, player is active)

        for i, message in enumerate(messages):
            draw_text(screen, message, 22, CREAM, center=(center, 586 + i * 19))

        for label, rect in self.button_rects(labels):
            pygame.draw.rect(screen, GOLD, rect, border_radius=10)
            draw_text(screen, label, 26, DARK, center=rect.center)

    def draw_player(self, screen, game, player, panel, is_active):
        pygame.draw.rect(screen, PANEL, panel, border_radius=16)
        if is_active:
            pygame.draw.rect(screen, GOLD, panel, 4, border_radius=16)

        draw_text(screen, game.player_name(player), 32, CREAM, center=(panel.centerx, panel.y + 28))
        draw_text(screen, f"{player.coins} coins", 36, GOLD, center=(panel.centerx, panel.y + 62))
        draw_text(screen, f"Cards: {game.hand_size(player)} of 3", 20, MUTED, center=(panel.centerx, panel.y + 98))

        for card, rect in self.card_rects(player, panel):
            pygame.draw.rect(screen, BUFF if card in player.buffs else NERF, rect, border_radius=8)
            draw_text(screen, card_name(card), 24, CREAM, center=rect.center)

        # Card this player used this turn
        if game.phase != Phase.GAME_OVER:
            used = game.buff if player is game.dropper else game.nerf
            if used:
                draw_text(screen, f"Played {card_name(used)}", 22, GOLD, center=(panel.centerx, panel.bottom - 18))
