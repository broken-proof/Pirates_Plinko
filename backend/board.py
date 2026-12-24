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



class Board:
    def __init__(self):
        self.barrels = [
            Barrel(1, 2, [Card.DOUBLE_COIN, Card.SECOND_CHANCE]),
            Barrel(2, 4, [Card.ARMOURED_SHIP, Card.RUM]),
            Barrel(3, 6, [Card.SAFETY_NET, Card.FOURTH_FLAG]),
            Barrel(4, 10),
            Barrel(5, 10),
            Barrel(6, 10),
            Barrel(7, 6, [Card.BARNACLES, Card.CHOP_CHOP]),
            Barrel(8, 4, [Card.CURRENT, Card.LIGHTNING_STRIKE]),
            Barrel(9, 2, [Card.HIJACK, Card.WHIRLPOOL]),
        ]
        # The multipliers for each number of flags per barrel
        self.flag_multipliers = {0: 1, 1: 2, 2: 2.5, 3: 3, 4: 3.5}

    #Helper Function: Just uses Binomial Distribution for Drop
    def drop(self, spot: int):
        if spot < 1 or spot > 5:
            raise ValueError("Spot must be from 1 to 5")
        barrel = spot
        bounces = []
        for r in range(4):
            bounce = random.randint(0, 1)
            bounces.append(bounce)
            barrel += bounce
        return barrel, bounces


    #Runs a full drop and works out what was won
    #Flags is a list of barrel numbers, repeats are allowed
    def run(self, spot: int, flags: list[int]):
        number, bounces = self.drop(spot)
        barrel = self.barrels[number - 1]
        flag_count = flags.count(number)
        coins = barrel.gold * self.flag_multipliers[flag_count]

        # Chests give 1 random card, or 2 if flagged
        cards = []
        if barrel.cards:
            amount = 2 if flag_count > 0 else 1
            cards = random.choices(barrel.cards, k=amount)

        return DropResult(coins, number, cards, bounces)