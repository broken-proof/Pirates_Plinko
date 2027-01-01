import pygame

from config import *
from backend.game import Game, Phase
from backend.player import Card
from frontend.animations import CoinAnimation
from frontend.board_view import BoardView
from frontend.card_popup import CardPopup
from frontend.hud import Hud
from frontend.turn_recap import TurnRecap

#The match itself, turns clicks into game moves
class GameScreen:
    def __init__(self, app, names):
        self.app = app
        self.cabin = app.cabin
        self.hud = Hud(self.cabin)
        self.card_popup = CardPopup()
        self.mouse = (0, 0)

        self.game = Game(*names)
        self.board_view = BoardView(self.game.board)
        self.clear_aim()
        self.pending_nerf = None # Nerf waiting for a barrel, flag or direction
        self.coins = [] # Coin animations for this turn
        self.coin_air_channels = {}
        self.recap = None # Turn recap, once the coins have landed
        self.open_card = None # Card shown large on screen

    def clear_aim(self):
        self.spot = None
        self.flags = []

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self.click(event.pos)
            elif event.button == 3:
                self.right_click(event.pos)

    def update(self, dt, mouse):
        self.mouse = mouse
        for coin in self.coins:
            started, landing_sound_due, landed = coin.update(dt)
            if started:
                channel = self.app.coin_in_air_sound.play(loops=-1, fade_ms=50)
                if channel is not None:
                    self.coin_air_channels[coin] = channel
            if landing_sound_due:
                self.app.coin_land_sound.play()
            if landed:
                channel = self.coin_air_channels.pop(coin, None)
                if channel is not None:
                    channel.fadeout(120)
        self.board_view.update(dt)
        self.hud.update(dt, self.game)

        if self.recap:
            self.recap.update(dt)
        elif self.game.phase == Phase.COLLECT and not self.is_dropping():
            self.recap = TurnRecap(self.game)

    #True while any coin is still falling
    def is_dropping(self):
        return any(not coin.is_done() for coin in self.coins)

    def drop_coins(self):
        drops = self.game.drop().drops
        same_barrel = len(drops) == 2 and drops[0].barrel == drops[1].barrel
        for i, drop in enumerate(drops):
            # Two coins in one barrel rest side by side
            shift = i * 28 - 14 if same_barrel else 0
            path = self.board_view.coin_path(self.game.drop_spot, drop.bounces, shift)
            self.coins.append(CoinAnimation(path, i * SECOND_COIN_DELAY))

    #---- What the screen shows ----

    #Player who has to do something
    def active_player(self):
        match self.game.phase:
            case Phase.NERF:
                return self.game.nerfer
            case Phase.DISCARD:
                return self.game.over_limit()
        return self.game.dropper

    def prompt(self):
        name = self.game.player_name(self.active_player())
        if self.is_dropping():
            return "Here it goes..."

        match self.game.phase:
            case Phase.BUFF:
                return f"{name}: play a buff or skip"
            case Phase.AIM:
                if self.spot is None:
                    return f"{name}: choose a drop spot"
                left = self.game.flags_allowed() - len(self.flags)
                return f"{name}: plant {left} more flag{'s' if left > 1 else ''}" if left else f"{name}: confirm your aim"
            case Phase.NERF:
                match self.pending_nerf:
                    case Card.LIGHTNING_STRIKE:
                        return f"{name}: choose a barrel to strike"
                    case Card.CHOP_CHOP:
                        return f"{name}: click a flagged barrel to remove a flag"
                    case Card.CURRENT:
                        return f"{name}: which way should the flags move?"
                return f"{name}: play a nerf or skip"
            case Phase.DROP:
                return f"{name}: drop the coin!"
            case Phase.COLLECT:
                return f"{name}: collect your winnings"
            case Phase.DISCARD:
                return f"{name}: too many cards, discard one"

    def buttons(self):
        if self.is_dropping():
            return []

        match self.game.phase:
            case Phase.BUFF:
                return ["Skip"]
            case Phase.AIM:
                labels = ["Clear"] if self.spot or self.flags else []
                if self.spot and len(self.flags) == self.game.flags_allowed():
                    labels.append("Confirm")
                return labels
            case Phase.NERF:
                if self.pending_nerf == Card.CURRENT:
                    return ["Left", "Right", "Cancel"]
                return ["Cancel"] if self.pending_nerf else ["Skip"]
            case Phase.DROP:
                return ["Drop"]
        return []

    #Cards the active player can click
    def usable_cards(self):
        match self.game.phase:
            case Phase.BUFF:
                return list(self.game.dropper.buffs)
            case Phase.NERF:
                # Only the chosen nerf stays lit while it needs a target
                return [self.pending_nerf] if self.pending_nerf else list(self.game.nerfer.nerfs)
            case Phase.DISCARD:
                player = self.game.over_limit()
                return list(player.buffs) + list(player.nerfs)
        return []

    #Barrels to highlight, only ones the coin can reach
    def open_barrels(self):
        if self.game.phase == Phase.AIM and self.spot and len(self.flags) < self.game.flags_allowed():
            return self.board_view.reachable(self.spot)
        if self.pending_nerf == Card.LIGHTNING_STRIKE:
            return self.board_view.reachable(self.game.drop_spot)
        if self.pending_nerf == Card.CHOP_CHOP:
            return self.game.flags
        return []

    def draw(self, screen):
        # The aim isn't saved in the game until it's confirmed
        aiming = self.game.phase == Phase.AIM
        spot = self.spot if aiming else self.game.drop_spot
        flags = self.flags if aiming else self.game.flags
        coins = [coin.position() for coin in self.coins]
        open_spots = range(1, 6) if aiming and spot is None else []
        hint = "Right-click a barrel to take back a flag" if aiming and flags else ""

        # Nothing behind the large card reacts to the mouse
        mouse = None if self.open_card else self.mouse

        self.cabin.draw(screen)
        self.board_view.draw(screen, spot, flags, coins, open_spots, self.open_barrels())
        self.hud.draw(screen, self.game, self.active_player(), self.usable_cards(),
                      self.prompt(), self.buttons(), self.game.notice, hint, mouse)
        if self.recap:
            self.recap.draw(screen, mouse)

        hovered = self.board_view.barrel_at(self.mouse)
        if self.open_card:
            self.card_popup.draw(screen, self.open_card)
        elif hovered and self.game.phase != Phase.COLLECT:
            flag_count = flags.count(hovered)
            self.board_view.draw_barrel_info(screen, hovered, flag_count, self.game.multipliers()[flag_count])

    #---- Clicks ----

    def click(self, pos):
        if self.is_dropping():
            return

        # The large card blocks everything behind it
        if self.open_card:
            if self.card_popup.closes(pos):
                self.open_card = None
            return

        self.open_card = self.hud.info_at(pos, self.game)
        if self.open_card:
            return

        if pygame.Rect(SETTINGS_RECT).collidepoint(pos):
            self.app.show_settings()
            return

        button = self.hud.button_at(pos, self.buttons())
        if button:
            self.click_button(button)
            return

        match self.game.phase:
            case Phase.BUFF:
                card = self.hud.card_at(pos, self.game, self.game.dropper)
                if card in self.usable_cards():
                    self.app.button_press_sound.play()
                    self.game.play_buff(card)
            case Phase.AIM:
                self.click_aim(pos)
            case Phase.NERF:
                self.click_nerf(pos)
            case Phase.DISCARD:
                card = self.hud.card_at(pos, self.game, self.game.over_limit())
                if card:
                    self.app.button_press_sound.play()
                    self.game.discard(card)
                    self.next_turn()
            case Phase.COLLECT:
                self.click_recap(pos)

    #Takes back a flag
    def right_click(self, pos):
        barrel = self.board_view.barrel_at(pos)
        if self.open_card is None and self.game.phase == Phase.AIM and barrel in self.flags:
            self.flags.remove(barrel)
            self.app.flag_remove_sound.play()

    def click_button(self, button):
        if button == "Clear" and self.flags:
            self.app.flag_remove_sound.play()
        else:
            self.app.button_press_sound.play()
        match button:
            case "Skip":
                if self.game.phase == Phase.BUFF:
                    self.game.play_buff(None)
                else:
                    self.game.play_nerf(None)
            case "Clear":
                self.clear_aim()
            case "Confirm":
                self.game.aim(self.spot, self.flags)
                self.clear_aim()
            case "Left" | "Right":
                self.play_pending(button.lower())
            case "Cancel":
                self.pending_nerf = None
            case "Drop":
                self.app.coin_drop_sound.play()
                self.drop_coins()

    #The first click shows every line, then Continue pays out
    def click_recap(self, pos):
        if self.recap is None:
            return
        if not self.recap.is_done():
            self.recap.finish()
        elif self.recap.continue_rect.collidepoint(pos):
            self.app.button_press_sound.play()
            self.game.finish_drop()
            self.recap = None
            self.next_turn()

    #Coins stay in the barrel while someone still has to discard
    def next_turn(self):
        if self.game.phase == Phase.GAME_OVER:
            self.app.show_end()
        elif self.game.phase != Phase.DISCARD:
            self.coins = []

    def click_aim(self, pos):
        spot = self.board_view.spot_at(pos)
        barrel = self.board_view.barrel_at(pos)
        if spot:
            self.app.button_press_sound.play()
            self.spot = spot
        elif barrel and len(self.flags) < self.game.flags_allowed():
            self.app.flag_place_sound.play()
            self.flags.append(barrel)

    def click_nerf(self, pos):
        barrel = self.board_view.barrel_at(pos)
        if self.pending_nerf == Card.LIGHTNING_STRIKE and barrel:
            self.app.button_press_sound.play()
            self.play_pending(barrel)
        elif self.pending_nerf == Card.CHOP_CHOP and barrel in self.game.flags:
            self.app.button_press_sound.play()
            self.play_pending(barrel)
        elif self.pending_nerf is None:
            card = self.hud.card_at(pos, self.game, self.game.nerfer)
            if card in (Card.LIGHTNING_STRIKE, Card.CHOP_CHOP, Card.CURRENT):
                self.app.button_press_sound.play()
                self.pending_nerf = card
            elif card in self.game.nerfer.nerfs:
                self.app.button_press_sound.play()
                self.game.play_nerf(card)

    #The card is only used up once its choice is made
    def play_pending(self, choice):
        self.game.play_nerf(self.pending_nerf, choice)
        self.pending_nerf = None
