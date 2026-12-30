import pygame

from config import *
from frontend.cabin import Cabin
from frontend.game_screen import GameScreen
from frontend.menu_screens import (EndScreen, HowToPlayScreen, NamesScreen,
                                   PauseScreen, StoryScreen, TitleScreen)

#Runs the window and shows one screen at a time
#Every screen has handle_event, update and draw
class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Pirate's Plinko")
        # The game always draws at WINDOW_SIZE and pygame scales it to the window
        self.window = pygame.display.set_mode(WINDOW_SIZE, pygame.SCALED | pygame.RESIZABLE)
        pygame.key.set_repeat(400, 40) # Holding backspace keeps deleting
        self.clock = pygame.time.Clock()
        self.cabin = Cabin()
        self.running = True
        self.show_title()

    def run(self):
        while self.running:
            # Seconds since the last frame, capped so a freeze doesn't skip the animation
            dt = min(self.clock.tick(FPS) / 1000, 0.05)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.screen.handle_event(event)

            self.cabin.update(dt)
            self.screen.update(dt, pygame.mouse.get_pos())
            self.screen.draw(self.window)
            pygame.display.flip()
        pygame.quit()

    #---- Moving between screens ----

    def show(self, screen):
        self.screen = screen

    def show_title(self):
        self.show(TitleScreen(self))

    def show_story(self):
        self.show(StoryScreen(self))

    def show_names(self):
        self.show(NamesScreen(self))

    def start_match(self, names):
        self.show(GameScreen(self, names))

    #Comes back to the screen it was opened from
    def show_how_to_play(self):
        self.show(HowToPlayScreen(self, self.screen))

    def show_pause(self):
        self.show(PauseScreen(self, self.screen))

    def show_end(self):
        self.show(EndScreen(self, self.screen.game))
