from enum import Enum

class Card:
    def __init__(self, value, type):
        self.value = value
        self.type = type

class Cards(Enum):
    SAFETY_NET = 1
    FOURTH_FLAG = 2
    ARMOURED_SHIP = 3
    RUM = 4
    DOUBLE_COIN = 5
    SECOND_CHANCE = 6
    BARNACLES = 7
    CHOP_CHOP = 8
    CURRENT = 9
    LIGHTNING_STRIKE = 10
    HIJACK = 11
    WHIRLPOOL = 12

class Player:
    def __init__(self):
        self.coins = 0
        self.cards = {}

    def get_card(self, card):
        if card in self.cards:
            self.cards[card] += 1
        else:
            self.cards[card] = 1

    def use_card(self, card):
        self.cards[card] -= 1
        if (self.cards[card] == 0):
            del self.cards[card]

    def add_coins(self, amount):
        self.coins += amount
        return self.coins