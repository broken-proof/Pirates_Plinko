import pygame

from config import *
from backend.game import HAND_LIMIT, TOTAL_TURNS, card_name
from frontend.card_info import CARD_INFO
from frontend.shapes import draw_box, draw_button, make_coin, mix
from frontend.text import draw_text, get_font

SIGN_RECT = pygame.Rect(275, 10, 730, 68)
MENU_RECT = pygame.Rect(280, 676, 84, 32)
MAIN_BUTTONS = ("Confirm", "Drop", "Left", "Right")

#Draws everything around the board: players, cards, notices and buttons
class Hud:
    def __init__(self, cabin):
        self.cabin = cabin
        self.panels = [pygame.Rect(rect) for rect in PANEL_RECTS]
        self.coin = make_coin()
        self.shown_coins = [0, 0] # Counts up to the real score

    def update(self, dt, game):
        for i, player in enumerate((game.player1, game.player2)):
            self.shown_coins[i] = min(player.coins, self.shown_coins[i] + 30 * dt)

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

    #The "?" on the right side of a card
    def info_rect(self, card_rect):
        return pygame.Rect(card_rect.right - 35, card_rect.centery - 13, 26, 26)

    #Returns the card whose "?" was clicked, from either player
    def info_at(self, pos, game):
        for player, panel in zip((game.player1, game.player2), self.panels):
            for card, rect in self.card_rects(player, panel):
                if self.info_rect(rect).collidepoint(pos):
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

    #Usable is the cards the active player can click
    #Mouse is None when nothing should react to it
    def draw(self, screen, game, active, usable, prompt, labels, notice, hint, mouse):
        center = WINDOW_SIZE[0] // 2
        turn = min(game.turns_played + 1, TOTAL_TURNS)
        draw_box(screen, SIGN_RECT, WOOD_DARK, 14, BRASS, 2, shadow=True)
        draw_text(screen, f"Turn {turn} of {TOTAL_TURNS}", 14, MUTED, center=(center, SIGN_RECT.y + 16))
        draw_text(screen, prompt, 25, CREAM, center=(center, SIGN_RECT.y + 43), max_width=SIGN_RECT.width - 40)

        for player, panel in zip((game.player1, game.player2), self.panels):
            is_active = player is active
            self.draw_player(screen, game, player, panel, is_active, usable if is_active else [], mouse)

        if notice:
            box = pygame.Rect(0, 0, get_font(19).size(notice)[0] + 48, 42)
            box.center = (center, 618)
            draw_box(screen, box, PARCHMENT, 12, BRASS, 2, shadow=True)
            draw_text(screen, notice, 19, DARK, center=box.center)
        elif hint:
            draw_text(screen, hint, 16, MUTED, center=(center, 618))

        menu = draw_button(screen, MENU_RECT, mouse is not None and MENU_RECT.collidepoint(mouse), False)
        draw_text(screen, "Menu", 16, DARK, center=menu.center)

        for label, rect in self.button_rects(labels):
            is_hovered = mouse is not None and rect.collidepoint(mouse)
            rect = draw_button(screen, rect, is_hovered, label in MAIN_BUTTONS)
            draw_text(screen, label, 19, DARK, center=rect.center)

    def draw_player(self, screen, game, player, panel, is_active, usable, mouse):
        draw_box(screen, panel, PANEL, 18, GOLD if is_active else mix(BRASS, PANEL, 0.6), 3, shadow=True)
        self.cabin.draw_lantern(screen, panel.centerx, is_active)

        draw_text(screen, game.player_name(player), 36, CREAM, center=(panel.centerx, panel.y + 32), title=True, max_width=panel.width - 30)
        screen.blit(self.coin, self.coin.get_rect(center=(panel.centerx - 34, panel.y + 70)))
        coins = self.shown_coins[0 if player is game.player1 else 1]
        draw_text(screen, int(coins), 28, GOLD, left=(panel.centerx - 12, panel.y + 70))
        draw_text(screen, f"Cards {game.hand_size(player)} / {HAND_LIMIT}", 14, MUTED, center=(panel.centerx, panel.y + 104))

        for card, rect in self.card_rects(player, panel):
            is_usable = card in usable
            is_hovered = mouse is not None and is_usable and rect.collidepoint(mouse)
            self.draw_card(screen, card, rect, is_usable, is_hovered)

        # Card this player used this turn
        used = game.buff if player is game.dropper else game.nerf
        if used:
            draw_text(screen, f"Played {card_name(used)}", 15, GOLD, center=(panel.centerx, panel.bottom - 20))

    #Cards that can't be used right now are faded
    def draw_card(self, screen, card, rect, is_usable, is_hovered):
        info = CARD_INFO[card]
        color = BUFF if info.kind == "buff" else NERF
        paper, ink = PARCHMENT, DARK
        if not is_usable:
            color = mix(color, PANEL, 0.45)
            paper, ink = mix(PARCHMENT, PANEL, 0.68), MUTED
        if is_hovered:
            rect = rect.move(0, -3)

        # The coloured box shows on the left as a stripe
        draw_box(screen, rect, color, 9, shadow=is_usable)
        draw_box(screen, (rect.x + 10, rect.y, rect.width - 10, rect.height), paper, 7)
        if is_usable:
            draw_box(screen, rect, None, 9, GOLD, 2)
        draw_text(screen, card_name(card), 16, ink, left=(rect.x + 20, rect.y + 16))
        draw_text(screen, f"{info.tier} {info.kind}", 12, color if is_usable else MUTED, left=(rect.x + 20, rect.y + 34))

        button = self.info_rect(rect)
        draw_box(screen, button, BRASS if is_usable else mix(BRASS, PANEL, 0.3), 13)
        draw_text(screen, "?", 17, DARK, center=button.center)
