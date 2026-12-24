import random
from backend.player import *
from dataclasses import dataclass, field

#Represents a barrel within the board
@dataclass
class Barrel:
    # Number on the board (1-9)
    number: int
    # Coins it will give
    gold: int
    # The possible cards it may give (empty for gold barrels)
    cards: list[Card] = field(default_factory=list)

#Stores everything that happened in one drop
@dataclass
class DropResult:
    coins: float
    barrel: int
    cards: list[Card] #Cards Won
    bounces: list[int] #Helps map out path of the ball



