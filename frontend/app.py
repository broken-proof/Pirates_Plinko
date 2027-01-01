from pathlib import Path

import pygame

from config import *
from frontend.cabin import Cabin
from frontend.game_screen import GameScreen
from frontend.menu_screens import (EndScreen, HowToPlayScreen, NamesScreen,
                                   SettingsScreen, StoryScreen, TitleScreen)

MUSIC_FADE_MS = 500

#Runs the window and shows one screen at a time
#Every screen has handle_event, update and draw
class App:
    def __init__(self):
        pygame.init()
        sounds = Path(__file__).parent / "assets" / "sounds"
        self.button_press_sound = pygame.mixer.Sound(str(sounds / "sfx_buttonPress.mp3"))
        self.coin_drop_sound = pygame.mixer.Sound(str(sounds / "sfx_coinDrop.ogg"))
        self.coin_in_air_sound = pygame.mixer.Sound(str(sounds / "sfx_coinInAir.ogg"))
        self.coin_land_sound = pygame.mixer.Sound(str(sounds / "sfx_coinLand.ogg"))
        self.flag_place_sound = pygame.mixer.Sound(str(sounds / "sfx_flagPlace.ogg"))
        self.flag_remove_sound = pygame.mixer.Sound(str(sounds / "sfx_flagRemove.ogg"))
        self.sfx_sounds = (
            self.button_press_sound,
            self.coin_drop_sound,
            self.coin_in_air_sound,
            self.coin_land_sound,
            self.flag_place_sound,
            self.flag_remove_sound,
        )
        self.sfx_volume = 1.0
        self.set_sfx_volume(self.sfx_volume)
        pygame.mixer.music.load(str(sounds / "BgAudio_Game.mp3"))
        self.music_volume = 1.0
        self.set_music_volume(self.music_volume)
        pygame.mixer.music.play(-1)
        self.music_restart_at = None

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

            self.update_music()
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
        pygame.mixer.music.fadeout(MUSIC_FADE_MS)
        self.music_restart_at = pygame.time.get_ticks() + MUSIC_FADE_MS
        self.show(GameScreen(self, names))

    def update_music(self):
        if self.music_restart_at is not None and pygame.time.get_ticks() >= self.music_restart_at:
            pygame.mixer.music.play(-1, fade_ms=MUSIC_FADE_MS)
            self.music_restart_at = None

    def set_music_volume(self, volume):
        self.music_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.music_volume)

    def set_sfx_volume(self, volume):
        self.sfx_volume = max(0.0, min(1.0, volume))
        for sound in self.sfx_sounds:
            sound.set_volume(self.sfx_volume)

    #Comes back to the screen it was opened from
    def show_how_to_play(self):
        self.show(HowToPlayScreen(self, self.screen))

    #Also pauses the match, since only the shown screen updates
    def show_settings(self):
        self.button_press_sound.play()
        self.show(SettingsScreen(self, self.screen, isinstance(self.screen, GameScreen)))

    def show_end(self):
        self.show(EndScreen(self, self.screen.game))
