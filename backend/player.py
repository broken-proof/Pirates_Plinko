from enum import Enum

class Card(Enum):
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
        self.buffs = {}
        self.nerfs = {}

    def is_buff_else_nerf(self, card):
        match card:
        #Buffs
            #Gold
            case Card.DOUBLE_COIN:
                return True
            case Card.SECOND_CHANCE:
                return True

            #Rare
            case Card.ARMOURED_SHIP:
                return True
            case Card.RUM:
                return True            

            #Common
            case Card.SAFETY_NET:
                return True
            case Card.FOURTH_FLAG:
                return True

        #Nerfs
            #Legendary
            case Card.HIJACK:
                return False
            case Card.WHIRLPOOL:
                return False

            #Rare
            case Card.CURRENT:
                return False
            case Card.LIGHTNING_STRIKE:
                return False            

            #Common
            case Card.BARNACLES:
                return False
            case Card.CHOP_CHOP:
                return False

    def get_card(self, card):
        is_buff = self.is_buff_else_nerf(card)

        if is_buff:
            if card in self.buffs:
                self.buffs[card] += 1
            else:
                self.buffs[card] = 1
        else:
            if card in self.nerfs:
                self.nerfs[card] += 1
            else:
                self.nerfs[card] = 1

    def use_card(self, card):
        is_buff = self.is_buff_else_nerf(card)
                
        if is_buff:
            self.buffs[card] -= 1
            if (self.buffs[card] == 0):
                del self.buffs[card]

        else:
            self.nerfs[card] -= 1
            if (self.nerfs[card] == 0):
                del self.nerfs[card]

        return card

    def add_coins(self, amount):
        self.coins += amount
        return self.coins