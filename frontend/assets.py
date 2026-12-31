from functools import lru_cache
from pathlib import Path
import pygame

from frontend.shapes import make_box

CARD_FOLDER = Path(__file__).parent / "assets" / "cards"

#Finds the picture for a card, like Rum.png, FourthFlag.png or "Fourth Flag.png"
#Returns None if it hasn't been made yet
@lru_cache(maxsize=None)
def load_card_image(card, size):
    # Ignores spaces, underscores and a final "s", and allows a shorter name
    # So Currents.png works for Current, and Lightning.png for Lightning Strike
    name = card.name.replace("_", "").lower()
    for path in CARD_FOLDER.glob("*.png"):
        file_name = path.stem.lower().replace(" ", "").replace("_", "").rstrip("s")
        if name.startswith(file_name):
            image = pygame.transform.smoothscale(pygame.image.load(path).convert_alpha(), size)
            # Rounds the corners
            corners = make_box(size, (255, 255, 255), 8, None, 0)
            image.blit(corners, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            return image
    return None
