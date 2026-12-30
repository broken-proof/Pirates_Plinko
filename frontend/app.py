import pygame

from config import *
from backend.game import Game, Phase
from backend.player import Card
from frontend.board_view import BoardView
from frontend.hud import Hud

#Runs the window and turns clicks into game moves
class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Pirate's Plinko")
        # The game always draws at WINDOW_SIZE and pygame scales it to the window
        self.screen = pygame.display.set_mode(WINDOW_SIZE, pygame.SCALED | pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.hud = Hud()
        self.new_game()

    def new_game(self):
        self.game = Game()
        self.board_view = BoardView(self.game.board)
        self.clear_aim()
        self.pending_nerf = None # Nerf waiting for a barrel, flag or direction

    def clear_aim(self):
        self.spot = None
        self.flags = []

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.click(event.pos)

            self.draw()
            pygame.display.flip()
            self.clock.tick(FPS)
        pygame.quit()

    #---- What the screen shows ----

    #Player who has to do something
    def active_player(self):
        match self.game.phase:
            case Phase.NERF:
                return self.game.nerfer
            case Phase.DISCARD:
                return self.game.over_limit()
            case Phase.GAME_OVER:
                return self.game.winner()
        return self.game.dropper

    def prompt(self):
        name = self.game.player_name(self.active_player())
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
            case Phase.GAME_OVER:
                return "It's a draw!" if self.game.winner() is None else f"{name} wins!"

    def buttons(self):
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
            case Phase.COLLECT:
                return ["Continue"]
            case Phase.GAME_OVER:
                return ["Play Again"]
        return []

    def draw(self):
        # The aim isn't saved in the game until it's confirmed
        aiming = self.game.phase == Phase.AIM
        spot = self.spot if aiming else self.game.drop_spot
        flags = self.flags if aiming else self.game.flags
        drops = self.game.result.drops if self.game.result else []

        self.screen.fill(BACKGROUND)
        self.board_view.draw(self.screen, spot, flags, drops)
        self.hud.draw(self.screen, self.game, self.active_player(), self.prompt(), self.buttons())

    #---- Clicks ----

    def click(self, pos):
        button = self.hud.button_at(pos, self.buttons())
        if button:
            self.click_button(button)
            return

        match self.game.phase:
            case Phase.BUFF:
                card = self.hud.card_at(pos, self.game, self.game.dropper)
                if card in self.game.dropper.buffs:
                    self.game.play_buff(card)
            case Phase.AIM:
                self.click_aim(pos)
            case Phase.NERF:
                self.click_nerf(pos)
            case Phase.DISCARD:
                card = self.hud.card_at(pos, self.game, self.game.over_limit())
                if card:
                    self.game.discard(card)

    def click_button(self, button):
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
                self.game.drop()
            case "Continue":
                self.game.finish_drop()
            case "Play Again":
                self.new_game()

    def click_aim(self, pos):
        spot = self.board_view.spot_at(pos)
        barrel = self.board_view.barrel_at(pos)
        if spot:
            self.spot = spot
        elif barrel and len(self.flags) < self.game.flags_allowed():
            self.flags.append(barrel)

    def click_nerf(self, pos):
        barrel = self.board_view.barrel_at(pos)
        if self.pending_nerf == Card.LIGHTNING_STRIKE and barrel:
            self.play_pending(barrel)
        elif self.pending_nerf == Card.CHOP_CHOP and barrel in self.game.flags:
            self.play_pending(barrel)
        elif self.pending_nerf is None:
            card = self.hud.card_at(pos, self.game, self.game.nerfer)
            if card in (Card.LIGHTNING_STRIKE, Card.CHOP_CHOP, Card.CURRENT):
                self.pending_nerf = card
            elif card in self.game.nerfer.nerfs:
                self.game.play_nerf(card)

    #The card is only used up once its choice is made
    def play_pending(self, choice):
        self.game.play_nerf(self.pending_nerf, choice)
        self.pending_nerf = None
