#Every screen except the match itself
import pygame

from config import *
from backend.game import WIN_COINS, card_name
from backend.player import Card
from frontend.card_art import draw_card_art
from frontend.card_info import CARD_INFO
from frontend.card_popup import CardPopup
from frontend.shapes import draw_box, draw_button, draw_settings_button, make_coin, mix
from frontend.story_art import ART_SIZE, make_story_art
from frontend.text import draw_text, get_font

CENTER = WINDOW_SIZE[0] // 2
NAME_LIMIT = 12

STORY = [
    ("By day...", "The crews of the Black Tide battle krakens, sirens and things with far too many teeth."),
    ("By night...", "They patch their sails, light the lanterns and argue over who gets the gold. "
                    "After one argument sank a perfectly good ship, they agreed to settle it with a game."),
    ("Pirate's Plinko", "They nailed some pegs to an old deck board, lined up nine barrels and dropped in a coin. "
                        "Tonight, two captains sit down to play."),
]

RULES = [
    ("Buff", "Play a buff card if you have one, or skip."),
    ("Aim", "Pick a drop spot, then plant 3 flags on the barrels you think the coin will hit."),
    ("Nerf", "Your opponent sees your aim and may play a nerf card."),
    ("Drop", "The coin bounces down and you collect what the barrel pays."),
]

NOTES = [
    "Flags multiply a barrel's gold: 1 flag x2, 2 flags x2.5, 3 flags x3 and 4 flags x3.5.",
    "Teal chests give buffs and red chests give nerfs. A flagged chest gives 2 cards instead of 1.",
    f"You can hold 3 cards. The first captain to reach {WIN_COINS} coins wins.",
    "If the captain who went first gets there, the other gets one last turn. Then the most coins wins.",
]

#Shared by every menu: buttons, mouse and background
class MenuScreen:
    def __init__(self, app):
        self.app = app
        self.mouse = (0, 0)
        self.buttons = [] # (label, rect, is_main)

    def add_button(self, label, center, is_main=False, width=180):
        rect = pygame.Rect(0, 0, width, 46)
        rect.center = center
        self.buttons.append((label, rect, is_main))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if pygame.Rect(SETTINGS_RECT).collidepoint(event.pos):
                self.click_settings()
                return
            for label, rect, _ in self.buttons:
                if rect.collidepoint(event.pos):
                    self.app.button_press_sound.play()
                    self.press(label)
                    return
            self.click(event.pos)

    def click_settings(self):
        self.app.show_settings()

    #What each button does
    def press(self, label):
        pass

    #Clicks that weren't on a button
    def click(self, pos):
        pass

    def update(self, dt, mouse):
        self.mouse = mouse

    def draw_cabin(self, screen):
        self.app.cabin.draw(screen)
        for panel in PANEL_RECTS:
            self.app.cabin.draw_lantern(screen, panel[0] + panel[2] // 2, True)
        draw_settings_button(screen, self.mouse)

    def draw_buttons(self, screen):
        for label, rect, is_main in self.buttons:
            rect = draw_button(screen, rect, rect.collidepoint(self.mouse), is_main)
            draw_text(screen, label, 20, DARK, center=rect.center)


class TitleScreen(MenuScreen):
    def __init__(self, app):
        super().__init__(app)
        self.add_button("Play", (CENTER, 430), True, 240)
        self.add_button("How to Play", (CENTER, 494), width=240)
        self.add_button("Quit", (CENTER, 558), width=240)

    def press(self, label):
        match label:
            case "Play":
                self.app.show_story()
            case "How to Play":
                self.app.show_how_to_play()
            case "Quit":
                self.app.running = False

    def draw(self, screen):
        self.draw_cabin(screen)
        sign = pygame.Rect(0, 130, 800, 220)
        sign.centerx = CENTER
        draw_box(screen, sign, WOOD_DARK, 26, BRASS, 4, shadow=True)
        draw_box(screen, sign.inflate(-26, -26), WOOD, 16)
        draw_text(screen, "Pirate's Plinko", 120, DARK, center=(CENTER + 4, 219), title=True)
        draw_text(screen, "Pirate's Plinko", 120, GOLD, center=(CENTER, 215), title=True)
        draw_text(screen, "Two captains. One coin. No refunds.", 22, CREAM, center=(CENTER, 304))
        self.draw_buttons(screen)


class StoryScreen(MenuScreen):
    def __init__(self, app):
        super().__init__(app)
        self.page = 0
        self.art = make_story_art()
        self.rect = pygame.Rect(0, 80, 680, 500)
        self.rect.centerx = CENTER
        self.add_button("Skip", (CENTER - 100, 640))
        self.add_button("Next", (CENTER + 100, 640), True)

    def press(self, label):
        if label == "Next" and self.page < len(STORY) - 1:
            self.page += 1
        else:
            self.app.show_names()

    def draw(self, screen):
        title, text = STORY[self.page]
        self.draw_cabin(screen)
        draw_box(screen, self.rect, PARCHMENT, 20, BRASS, 4, shadow=True)
        art_rect = pygame.Rect((0, self.rect.y + 36), ART_SIZE)
        art_rect.centerx = CENTER
        screen.blit(self.art[self.page], art_rect)
        draw_box(screen, art_rect.inflate(6, 6), None, 8, BRASS, 4)

        draw_text(screen, title, 46, DARK, center=(CENTER, self.rect.y + 288), title=True)
        draw_text(screen, text, 21, DARK, top=(CENTER, self.rect.y + 324), wrap=580)
        for i in range(len(STORY)):
            pygame.draw.circle(screen, NERF if i == self.page else MUTED, (CENTER + (i - 1) * 24, self.rect.bottom - 26), 6)
        self.draw_buttons(screen)


class NamesScreen(MenuScreen):
    def __init__(self, app):
        super().__init__(app)
        self.names = ["", ""]
        self.active = 0 # Box being typed in
        self.time = 0
        self.boxes = [pygame.Rect(CENTER - 190, 262, 380, 58), pygame.Rect(CENTER - 190, 392, 380, 58)]
        self.add_button("Back", (CENTER - 100, 540))
        self.add_button("Start Game", (CENTER + 100, 540), True)

    def handle_event(self, event):
        super().handle_event(event)
        if event.type != pygame.KEYDOWN:
            return

        name = self.names[self.active]
        if event.key == pygame.K_BACKSPACE:
            self.names[self.active] = name[:-1]
        elif event.key == pygame.K_TAB:
            self.active = 1 - self.active
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if self.active == 0:
                self.active = 1
            else:
                self.press("Start Game")
        elif len(name) < NAME_LIMIT and event.unicode.isprintable() and self.can_draw(event.unicode):
            self.names[self.active] += event.unicode

    #The pirate font doesn't have every letter
    def can_draw(self, letter):
        if letter in ("", " "):
            return letter == " "
        # Missing letters have no width
        left, right, *_ = get_font(36, title=True).metrics(letter)[0]
        return right > left

    def click(self, pos):
        for i, box in enumerate(self.boxes):
            if box.collidepoint(pos):
                self.active = i

    def press(self, label):
        if label == "Back":
            self.app.show_title()
            return

        # Blank names get a default
        first = self.names[0].strip() or "Captain 1"
        second = self.names[1].strip() or "Captain 2"
        if first.lower() == second.lower():
            second += " II"
        self.app.start_match((first, second))

    def update(self, dt, mouse):
        super().update(dt, mouse)
        self.time += dt

    def draw(self, screen):
        self.draw_cabin(screen)
        panel = pygame.Rect(0, 110, 640, 480)
        panel.centerx = CENTER
        draw_box(screen, panel, PARCHMENT, 20, BRASS, 4, shadow=True)
        draw_text(screen, "Who sits at the table tonight?", 46, DARK, center=(CENTER, 172), title=True)

        for i, box in enumerate(self.boxes):
            is_active = i == self.active
            draw_text(screen, "First captain" if i == 0 else "Second captain", 17, WOOD, center=(CENTER, box.y - 20))
            draw_box(screen, box, CREAM, 12, NERF if is_active else BRASS, 3 if is_active else 2)
            name = self.names[i]
            if name:
                draw_text(screen, name, 34, DARK, center=box.center, title=True)
            else:
                draw_text(screen, f"Captain {i + 1}", 34, MUTED, center=box.center, title=True)
            # Blinking cursor
            if is_active and self.time % 1 < 0.5:
                x = box.centerx + get_font(34, title=True).size(name)[0] // 2 + 4
                pygame.draw.line(screen, DARK, (x, box.y + 14), (x, box.bottom - 14), 2)
        self.draw_buttons(screen)


class HowToPlayScreen(MenuScreen):
    #Back is the screen to return to
    def __init__(self, app, back):
        super().__init__(app)
        self.back = back
        self.showing_cards = False
        self.open_card = None
        self.popup = CardPopup()
        self.rect = pygame.Rect(0, 86, 1000, 498)
        self.rect.centerx = CENTER
        self.card_rects = {}
        self.pictures = {}
        for i, card in enumerate(Card):
            self.card_rects[card] = pygame.Rect(self.rect.x + 35 + (i % 6) * 157, 176 + (i // 6) * 201, 145, 185)
            picture = pygame.Surface((280, 170), pygame.SRCALPHA)
            draw_card_art(picture, card, picture.get_rect())
            self.pictures[card] = pygame.transform.smoothscale(picture, (125, 76))
        self.set_page(False)

    def set_page(self, showing_cards):
        self.showing_cards = showing_cards
        self.buttons = []
        self.add_button("Back", (CENTER - 100, 645))
        self.add_button("Rules" if showing_cards else "Card Guide", (CENTER + 100, 645), True)

    def handle_event(self, event):
        # The large card blocks everything behind it
        if self.open_card:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.popup.closes(event.pos):
                self.open_card = None
            return
        super().handle_event(event)

    def press(self, label):
        if label == "Back":
            self.app.show(self.back)
        else:
            self.set_page(not self.showing_cards)

    def click(self, pos):
        if self.showing_cards:
            for card, rect in self.card_rects.items():
                if rect.collidepoint(pos):
                    self.open_card = card

    def draw(self, screen):
        self.draw_cabin(screen)
        draw_box(screen, self.rect, PARCHMENT, 20, BRASS, 4, shadow=True)
        if self.showing_cards:
            self.draw_cards(screen)
        else:
            self.draw_rules(screen)
        self.draw_buttons(screen)
        if self.open_card:
            self.popup.draw(screen, self.open_card)

    def draw_rules(self, screen):
        draw_text(screen, "How to Play", 50, DARK, center=(CENTER, 130), title=True)
        left = self.rect.x + 60
        for i, (name, text) in enumerate(RULES):
            y = 196 + i * 56
            draw_box(screen, (left, y - 20, 40, 40), GOLD, 20, BRASS, 2)
            draw_text(screen, i + 1, 22, DARK, center=(left + 20, y))
            draw_text(screen, name, 30, NERF, left=(left + 60, y), title=True)
            draw_text(screen, text, 18, DARK, left=(left + 140, y))
        pygame.draw.line(screen, BRASS, (left, 412), (self.rect.right - 60, 412), 2)
        for i, note in enumerate(NOTES):
            draw_text(screen, note, 18, DARK, left=(left, 444 + i * 34))

    def draw_cards(self, screen):
        draw_text(screen, "Card Guide", 44, DARK, center=(CENTER, 118), title=True)
        draw_text(screen, "Click a card to learn more", 16, WOOD, center=(CENTER, 153))
        for card, rect in self.card_rects.items():
            info = CARD_INFO[card]
            color = BUFF if info.kind == "buff" else NERF
            if rect.collidepoint(self.mouse) and not self.open_card:
                rect = rect.move(0, -4)
            draw_box(screen, rect, mix(CREAM, color, CARD_TINT), 12, color, 4, shadow=True)
            screen.blit(self.pictures[card], (rect.x + 10, rect.y + 12))
            draw_text(screen, card_name(card), 24, DARK, center=(rect.centerx, rect.y + 116), title=True, max_width=125)
            draw_text(screen, info.tier, 14, color, center=(rect.centerx, rect.y + 144))
            draw_text(screen, info.kind.title(), 14, color, center=(rect.centerx, rect.y + 163))


#Small menu over any screen, back is the screen it was opened from
class SettingsScreen(MenuScreen):
    def __init__(self, app, back, in_match):
        super().__init__(app)
        self.back = back
        self.shade = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        self.shade.fill((0, 0, 0, 150))
        self.music_slider = pygame.Rect(CENTER - 140, 324, 280, 10)
        self.sfx_slider = pygame.Rect(CENTER - 140, 392, 280, 10)
        self.sliders = {"music": self.music_slider, "sfx": self.sfx_slider}
        self.dragging_volume = None
        self.add_button("Resume" if in_match else "Close", (CENTER, 252), True, 220)
        # The title screen already has its own buttons
        if in_match:
            self.add_button("How to Play", (CENTER, 474), width=220)
            self.add_button("Main Menu", (CENTER, 534), width=220)
        elif not isinstance(back, TitleScreen):
            self.add_button("Main Menu", (CENTER, 474), width=220)
        self.panel = pygame.Rect(0, 145, 460, 265 + 60 * len(self.buttons))
        self.panel.centerx = CENTER

    #Clicking the gear again closes the menu
    def click_settings(self):
        self.press("Close")

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for name, rect in self.sliders.items():
                if rect.inflate(0, 26).collidepoint(event.pos):
                    self.dragging_volume = name
                    self.change_volume(name, event.pos[0])
                    return
        elif event.type == pygame.MOUSEMOTION and self.dragging_volume:
            self.change_volume(self.dragging_volume, event.pos[0])
            return
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.dragging_volume:
            self.dragging_volume = None
            return
        super().handle_event(event)

    def change_volume(self, name, x):
        slider = self.sliders[name]
        volume = (x - slider.left) / slider.width
        if name == "music":
            self.app.set_music_volume(volume)
        else:
            self.app.set_sfx_volume(volume)

    def draw_volume_slider(self, screen, name, label, rect, y):
        volume = self.app.music_volume if name == "music" else self.app.sfx_volume
        draw_text(screen, f"{label}  {round(volume * 100)}%", 18, DARK, center=(CENTER, y))
        pygame.draw.rect(screen, WOOD_DARK, rect, border_radius=5)
        filled = rect.copy()
        filled.width = round(rect.width * volume)
        if filled.width:
            pygame.draw.rect(screen, GOLD, filled, border_radius=5)
        thumb_x = round(rect.left + rect.width * volume)
        pygame.draw.circle(screen, BRASS, (thumb_x, rect.centery), 11)
        pygame.draw.circle(screen, CREAM, (thumb_x, rect.centery), 7)

    def press(self, label):
        match label:
            case "Resume" | "Close":
                self.app.show(self.back)
            case "How to Play":
                self.app.show_how_to_play()
            case "Main Menu":
                self.app.show_title()

    def draw(self, screen):
        self.back.draw(screen)
        screen.blit(self.shade, (0, 0))
        draw_settings_button(screen, self.mouse)
        draw_box(screen, self.panel, PARCHMENT, 20, BRASS, 4, shadow=True)
        draw_text(screen, "Settings", 46, DARK, center=(CENTER, 190), title=True)
        self.draw_buttons(screen)
        self.draw_volume_slider(screen, "music", "Music", self.music_slider, 301)
        self.draw_volume_slider(screen, "sfx", "Sound Effects", self.sfx_slider, 369)


class EndScreen(MenuScreen):
    def __init__(self, app, game):
        super().__init__(app)
        self.game = game
        self.coin = make_coin()
        self.add_button("Main Menu", (CENTER - 100, 600))
        self.add_button("Play Again", (CENTER + 100, 600), True)

    def press(self, label):
        if label == "Play Again":
            self.app.start_match(self.game.names)
        else:
            self.app.show_title()

    def draw(self, screen):
        game = self.game
        winner = game.winner()
        self.draw_cabin(screen)
        panel = pygame.Rect(0, 90, 740, 460)
        panel.centerx = CENTER
        draw_box(screen, panel, PARCHMENT, 20, BRASS, 4, shadow=True)
        title = "It's a draw!" if winner is None else f"{game.player_name(winner)} wins!"
        draw_text(screen, title, 68, NERF, center=(CENTER, 154), title=True, max_width=660)
        line = "Split the gold and call it a truce." if winner is None else "The gold, the glory and the good chair."
        draw_text(screen, line, 18, WOOD, center=(CENTER, 206), italic=True)

        for i, player in enumerate((game.player1, game.player2)):
            box = pygame.Rect(CENTER - 330 + i * 340, 240, 320, 280)
            draw_box(screen, box, CREAM, 16, GOLD if player is winner else BRASS, 5 if player is winner else 2)
            draw_text(screen, game.names[i], 40, DARK, center=(box.centerx, box.y + 42), title=True, max_width=280)
            screen.blit(self.coin, self.coin.get_rect(center=(box.centerx - 44, box.y + 104)))
            draw_text(screen, int(player.coins), 48, DARK, left=(box.centerx - 20, box.y + 104))
            pygame.draw.line(screen, BRASS, (box.x + 40, box.y + 150), (box.right - 40, box.y + 150), 2)
            played = sum(1 for owner, card in game.used_cards if owner is player)
            draw_text(screen, f"Best turn: {game.best_drop[i]} coins", 19, DARK, center=(box.centerx, box.y + 186))
            draw_text(screen, f"Cards played: {played}", 19, DARK, center=(box.centerx, box.y + 224))
        self.draw_buttons(screen)
