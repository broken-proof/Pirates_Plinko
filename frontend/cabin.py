#The ship cabin behind every screen
import math
import random
import pygame

from config import *
from frontend.shapes import SCALE, big, mix, smooth

#Soft light, added on top of what is behind it
def make_glow(radius, strength):
    glow = pygame.Surface((radius * 2, radius * 2))
    for r in range(radius, 0, -2):
        amount = strength * (1 - r / radius) ** 2
        pygame.draw.circle(glow, [int(c * amount) for c in LANTERN], (radius, radius), r)
    return glow

#Horizontal boards with a little grain, the same every time
def draw_planks(surface, rect, color, height, seed):
    rng = random.Random(seed)
    old_clip = surface.get_clip()
    surface.set_clip(rect)
    for y in range(rect.top, rect.bottom, height):
        shade = mix(color, (0, 0, 0), rng.uniform(0, 0.14))
        pygame.draw.rect(surface, shade, (rect.x, y, rect.width, height))
        for _ in range(7):
            grain_x = rng.randint(rect.left - 80, rect.right)
            grain_y = y + rng.randint(6, height - 6)
            pygame.draw.line(surface, mix(shade, (0, 0, 0), 0.12), (grain_x, grain_y), (grain_x + rng.randint(60, 220), grain_y))
        pygame.draw.line(surface, mix(shade, (0, 0, 0), 0.4), (rect.x, y), (rect.right, y), 2)
        pygame.draw.line(surface, mix(shade, (255, 255, 255), 0.05), (rect.x, y + 2), (rect.right, y + 2))
        joint = rng.randint(rect.left + 60, rect.right - 60)
        pygame.draw.line(surface, mix(shade, (0, 0, 0), 0.4), (joint, y), (joint, y + height), 2)
    surface.set_clip(old_clip)

#Round window with the night sea outside
def make_porthole(radius, has_moon):
    size = radius * 2
    def paint(surface):
        c = radius * SCALE
        inside = (radius - 11) * SCALE
        view = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        view.fill(NIGHT)
        rng = random.Random(4 if has_moon else 9)
        for _ in range(16):
            pygame.draw.circle(view, CREAM, (rng.randint(30, size * SCALE - 30), rng.randint(30, int(c * 1.05))), rng.randint(2, 4))
        if has_moon:
            pygame.draw.circle(view, (250, 240, 210), (c + 45, c - 50), 34)
            pygame.draw.circle(view, NIGHT, (c + 60, c - 60), 29)
        for row, shade in enumerate((0.15, 0.35, 0.55)):
            top = c * 1.12 + row * 34
            wave = [(x, top + 7 * math.sin(x / 24 + row * 2)) for x in range(0, size * SCALE + 12, 12)]
            pygame.draw.polygon(view, mix(SEA, NIGHT, shade), wave + [(size * SCALE, size * SCALE), (0, size * SCALE)])
        # Only keep the part inside the ring
        mask = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        pygame.draw.circle(mask, (255, 255, 255), (c, c), inside)
        view.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)

        pygame.draw.circle(surface, mix(BRASS, DARK, 0.5), (c, c), c)
        pygame.draw.circle(surface, BRASS, (c, c), c - 5)
        pygame.draw.circle(surface, mix(BRASS, DARK, 0.5), (c, c), inside + 4)
        surface.blit(view, (0, 0))
        for i in range(8):
            angle = i * math.pi / 4 + 0.4
            bolt = (c + math.cos(angle) * (c - 18), c + math.sin(angle) * (c - 18))
            pygame.draw.circle(surface, mix(BRASS, DARK, 0.45), bolt, 7)
    return smooth((size, size), paint)

def make_lantern(is_lit):
    def paint(surface):
        metal = mix(BRASS, DARK, 0.35)
        pygame.draw.line(surface, DARK, big(30, 0), big(30, 14), 6)
        pygame.draw.circle(surface, metal, big(30, 20), 8 * SCALE, 6)
        pygame.draw.polygon(surface, metal, [big(18, 34), big(42, 34), big(36, 25), big(24, 25)])
        glass = (255, 214, 130) if is_lit else (92, 70, 54)
        pygame.draw.rect(surface, glass, big(17, 34, 26, 36), border_radius=6 * SCALE)
        if is_lit:
            pygame.draw.ellipse(surface, (255, 246, 214), big(24, 43, 12, 22))
        for x in (17, 29, 41):
            pygame.draw.line(surface, metal, big(x, 34), big(x, 70), 5)
        pygame.draw.rect(surface, metal, big(14, 68, 32, 8), border_radius=6)
    return smooth((60, 78), paint)


class Cabin:
    def __init__(self):
        self.wall = pygame.Surface(WINDOW_SIZE)
        draw_planks(self.wall, self.wall.get_rect(), WALL, 60, 1)
        self.wall.blit(make_glow(620, 0.16), (20, -270), special_flags=pygame.BLEND_RGB_ADD)

        # Under the player panels
        for x, has_moon in ((137, True), (1142, False)):
            porthole = make_porthole(58, has_moon)
            self.wall.blit(porthole, porthole.get_rect(center=(x, 646)))

        self.lantern_on = make_lantern(True)
        self.lantern_off = make_lantern(False)
        # Dim to bright, for the flicker
        self.glows = [make_glow(260, 0.36 + i * 0.015) for i in range(8)]
        self.time = 0

    def update(self, dt):
        self.time += dt

    def draw(self, screen):
        screen.blit(self.wall, (0, 0))

    #Hangs above a player's panel, lit when it's their move
    def draw_lantern(self, screen, x, is_lit):
        if is_lit:
            # Two waves together look less regular, x keeps the lanterns out of step
            flicker = math.sin(self.time * 2.3 + x) + math.sin(self.time * 5.1 + x)
            glow = self.glows[int((flicker + 2) / 4 * 7.99)]
            screen.blit(glow, glow.get_rect(center=(x, 52)), special_flags=pygame.BLEND_RGB_ADD)
        lantern = self.lantern_on if is_lit else self.lantern_off
        screen.blit(lantern, lantern.get_rect(midtop=(x, 0)))
