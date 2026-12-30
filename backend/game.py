#Rules of the game, split into steps so the frontend can call them
#No printing, typing or pygame in here
from dataclasses import dataclass
from enum import Enum
import random

from backend.board import Board, DropResult
from backend.player import Card, Player

TOTAL_TURNS = 16
HAND_LIMIT = 3

#What the game is waiting for
class Phase(Enum):
    BUFF = 1
    AIM = 2
    NERF = 3
    DROP = 4
    COLLECT = 5
    DISCARD = 6
    GAME_OVER = 7

#What each player gets from a turn
@dataclass
class TurnResult:
    drops: list[DropResult] # Every coin dropped, before card effects
    coins: int
    cards: list[Card]
    stolen_coins: int # Goes to the nerfer
    stolen_cards: list[Card]

#FOURTH_FLAG -> Fourth Flag
def card_name(card):
    return card.name.replace("_", " ").title()


class Game:
    def __init__(self):
        self.player1 = Player()
        self.player2 = Player()
        self.board = Board()
        self.turn = 1 # Player dropping (1 or 2)
        self.turns_played = 0
        self.used_cards = []
        self.start_turn()

    #Clears last turn and sets who drops
    def start_turn(self):
        self.buff = None
        self.nerf = None
        self.nerf_choice = None
        self.drop_spot = None
        self.flags = []
        self.result = None
        self.messages = [] # What happened this turn

        if self.turn == 1:
            self.dropper, self.nerfer = self.player1, self.player2
        else:
            self.dropper, self.nerfer = self.player2, self.player1

        # Nothing to choose without a buff
        self.phase = Phase.BUFF if self.dropper.buffs else Phase.AIM

    def player_name(self, player):
        return "Player 1" if player is self.player1 else "Player 2"

    def hand_size(self, player):
        return sum(player.buffs.values()) + sum(player.nerfs.values())

    #Player who has to discard, None if nobody
    def over_limit(self):
        for player in (self.dropper, self.nerfer):
            if self.hand_size(player) > HAND_LIMIT:
                return player
        return None

    #Multiplier for each number of flags this turn
    def multipliers(self):
        if self.buff == Card.RUM:
            # Each flag count moves up one level, capped at 3.5
            return {0: 1, 1: 2.5, 2: 3, 3: 3.5, 4: 3.5}
        return self.board.flag_multipliers

    def flags_allowed(self):
        return 4 if self.buff == Card.FOURTH_FLAG else 3

    #Card is None to skip
    def play_buff(self, card):
        if card is not None:
            self.buff = self.dropper.use_card(card)
            self.used_cards.append(card)
        self.phase = Phase.AIM

    def aim(self, spot, flags):
        self.drop_spot = spot
        self.flags = list(flags)

        if self.buff == Card.ARMOURED_SHIP:
            self.messages.append("Armoured Ship: nerfs are blocked this turn")
            self.phase = Phase.DROP
        elif self.nerfer.nerfs:
            self.phase = Phase.NERF
        else:
            self.phase = Phase.DROP

    #Card is None to skip
    #Choice is a barrel (Lightning Strike, Chop Chop) or "left"/"right" (Current)
    def play_nerf(self, card, choice=None):
        if card is not None:
            self.nerf = self.nerfer.use_card(card)
            self.nerf_choice = choice
            self.used_cards.append(card)
            self.nerf_aim()
        self.phase = Phase.DROP

    #Nerfs that change the flags or drop spot
    def nerf_aim(self):
        match self.nerf:
            case Card.CHOP_CHOP:
                self.flags.remove(self.nerf_choice)
                self.messages.append(f"Chop Chop: removed a flag from barrel {self.nerf_choice}")

            case Card.CURRENT:
                move = -1 if self.nerf_choice == "left" else 1
                # Flags at the edge stay on the board
                self.flags = [min(9, max(1, flag + move)) for flag in self.flags]
                self.messages.append(f"Current: flags moved {self.nerf_choice}")

            case Card.WHIRLPOOL:
                self.drop_spot = random.randint(1, 5)
                self.messages.append(f"Whirlpool: the drop spot is now {self.drop_spot}")

    #Works out the drop but doesn't pay yet, so the coin can land first
    def drop(self):
        self.board.flag_multipliers = self.multipliers()

        drops = [self.board.run(self.drop_spot, self.flags)]
        if self.buff in (Card.DOUBLE_COIN, Card.SECOND_CHANCE):
            drops.append(self.board.run(self.drop_spot, self.flags))

        # Reset Rum
        self.board.flag_multipliers = {0: 1, 1: 2, 2: 2.5, 3: 3, 4: 3.5}

        for drop in drops:
            self.messages.append(f"Landed in barrel {drop.barrel} for {int(drop.coins)} coins")

        dropper = self.player_name(self.dropper)
        main = drops[0]
        if self.buff == Card.SECOND_CHANCE:
            if drops[1].coins > main.coins:
                main = drops[1]
            self.messages.append(f"Second Chance: {dropper} keeps barrel {main.barrel}")
        coins, cards = main.coins, main.cards
        stolen_coins, stolen_cards = 0, []

        if self.buff == Card.SAFETY_NET and main.barrel not in self.flags:
            coins += 3
            self.messages.append(f"Safety Net: {dropper} gains 3 extra coins")

        match self.nerf:
            case Card.BARNACLES:
                if main.barrel in self.flags:
                    coins = max(0, coins - 3)
                    self.messages.append(f"Barnacles: {dropper} loses 3 coins")

            case Card.LIGHTNING_STRIKE:
                if main.barrel == self.nerf_choice:
                    coins //= 2
                    cards = cards[:len(cards) // 2]
                    self.messages.append(f"Lightning Strike: {dropper}'s winnings are halved")

            case Card.HIJACK:
                coins //= 2
                cards = cards[:len(cards) // 2]
                stolen_coins, stolen_cards = coins, cards
                self.messages.append(f"Hijack: {self.winnings(self.nerfer, 'steals', stolen_coins, stolen_cards)}")

        # Nerfs don't affect the second coin
        if self.buff == Card.DOUBLE_COIN:
            coins += drops[1].coins
            cards = cards + drops[1].cards

        self.messages.append(self.winnings(self.dropper, 'gets', coins, cards))
        self.result = TurnResult(drops, int(coins), cards, int(stolen_coins), stolen_cards)
        self.phase = Phase.COLLECT
        return self.result

    def winnings(self, player, verb, coins, cards):
        items = [f"{int(coins)} coins"] + [card_name(card) for card in cards]
        return f"{self.player_name(player)} {verb} " + ", ".join(items)

    #Pays both players
    def finish_drop(self):
        self.dropper.add_coins(self.result.coins)
        for card in self.result.cards:
            self.dropper.get_card(card)

        self.nerfer.add_coins(self.result.stolen_coins)
        for card in self.result.stolen_cards:
            self.nerfer.get_card(card)

        self.end_turn()

    #Discards 1 card from whoever is over the limit
    def discard(self, card):
        self.over_limit().use_card(card)
        self.end_turn()

    #Waits for discards, then swaps players
    def end_turn(self):
        if self.over_limit():
            self.phase = Phase.DISCARD
            return

        self.turns_played += 1
        if self.turns_played == TOTAL_TURNS:
            self.phase = Phase.GAME_OVER
            return

        self.turn = 3 - self.turn
        self.start_turn()

    #Returns the winning player, None for a draw
    def winner(self):
        if self.player1.coins == self.player2.coins:
            return None
        return self.player1 if self.player1.coins > self.player2.coins else self.player2
