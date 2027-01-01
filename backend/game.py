#Rules of the game, split into steps so the frontend can call them
#No printing, typing or pygame in here
from dataclasses import dataclass
from enum import Enum
import random

from backend.board import Board, DropResult
from backend.player import Card, Player

WIN_COINS = 200 # First player to reach this wins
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

#One line of the payout, coins is how much it added or took away
@dataclass
class Step:
    label: str
    coins: int = 0

#What each player gets from a turn
@dataclass
class TurnResult:
    drops: list[DropResult] # Every coin dropped, before card effects
    coins: int
    cards: list[Card]
    stolen_coins: int # Goes to the nerfer
    stolen_cards: list[Card]
    steps: list[Step] # How the dropper's coins were worked out

#FOURTH_FLAG -> Fourth Flag
def card_name(card):
    return card.name.replace("_", " ").title()


class Game:
    def __init__(self, name1="Player 1", name2="Player 2"):
        self.names = (name1, name2)
        self.player1 = Player()
        self.player2 = Player()
        self.board = Board()
        self.turn = 1 # Player dropping (1 or 2)
        self.turns_played = 0
        self.last_chance = False # True when player 2 gets one final turn
        self.used_cards = [] # (player, card)
        self.best_drop = [0, 0] # Most coins each player got in one turn
        self.start_turn()

    #Clears last turn and sets who drops
    def start_turn(self):
        self.buff = None
        self.nerf = None
        self.nerf_choice = None
        self.drop_spot = None
        self.flags = []
        self.result = None
        self.notice = "" # Card effect that happened before the drop

        if self.turn == 1:
            self.dropper, self.nerfer = self.player1, self.player2
        else:
            self.dropper, self.nerfer = self.player2, self.player1

        # Nothing to choose without a buff
        self.phase = Phase.BUFF if self.dropper.buffs else Phase.AIM

    def player_name(self, player):
        return self.names[0] if player is self.player1 else self.names[1]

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
            self.used_cards.append((self.dropper, card))
        self.phase = Phase.AIM

    def aim(self, spot, flags):
        self.drop_spot = spot
        self.flags = list(flags)

        if self.buff == Card.ARMOURED_SHIP:
            self.notice = "Armoured Ship: nerfs are blocked this turn"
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
            self.used_cards.append((self.nerfer, card))
            self.nerf_aim()
        self.phase = Phase.DROP

    #Nerfs that change the flags or drop spot
    def nerf_aim(self):
        match self.nerf:
            case Card.CHOP_CHOP:
                self.flags.remove(self.nerf_choice)
                self.notice = f"Chop Chop: a flag was cut down at barrel {self.nerf_choice}"

            case Card.CURRENT:
                move = -1 if self.nerf_choice == "left" else 1
                # Flags at the edge stay on the board
                self.flags = [min(9, max(1, flag + move)) for flag in self.flags]
                self.notice = f"Current: every flag drifted {self.nerf_choice}"

            case Card.WHIRLPOOL:
                self.drop_spot = random.randint(1, 5)
                self.notice = f"Whirlpool: the coin now drops from spot {self.drop_spot}"

    #Works out the drop but doesn't pay yet, so the coin can land first
    def drop(self):
        multipliers = self.multipliers()
        self.board.flag_multipliers = multipliers

        drops = [self.board.run(self.drop_spot, self.flags)]
        if self.buff in (Card.DOUBLE_COIN, Card.SECOND_CHANCE):
            drops.append(self.board.run(self.drop_spot, self.flags))

        # Reset Rum
        self.board.flag_multipliers = {0: 1, 1: 2, 2: 2.5, 3: 3, 4: 3.5}

        steps = []
        main = drops[0]
        if self.buff == Card.SECOND_CHANCE:
            other = drops[1]
            if other.coins > main.coins:
                main, other = other, main
            steps.append(Step(f"Second Chance: threw back barrel {other.barrel} ({int(other.coins)} coins)"))

        steps += self.drop_steps(main, multipliers)
        coins, cards = main.coins, main.cards
        stolen_coins, stolen_cards = 0, []

        if self.buff == Card.SAFETY_NET and main.barrel not in self.flags:
            coins += 3
            steps.append(Step("Safety Net", 3))

        match self.nerf:
            case Card.BARNACLES:
                if main.barrel in self.flags:
                    steps.append(Step("Barnacles", int(max(0, coins - 3) - coins)))
                    coins = max(0, coins - 3)

            case Card.LIGHTNING_STRIKE:
                if main.barrel == self.nerf_choice:
                    half, half_cards = coins // 2, cards[:len(cards) // 2]
                    lost = len(cards) - len(half_cards)
                    steps.append(Step(f"Lightning Strike (halved{self.lost_text(lost)})", int(half - coins)))
                    coins, cards = half, half_cards

            case Card.HIJACK:
                half, half_cards = coins // 2, cards[:len(cards) // 2]
                # Both players get half, so an odd card is lost
                lost = len(cards) - 2 * len(half_cards)
                steps.append(Step(f"Hijack (halved{self.lost_text(lost)})", int(half - coins)))
                coins, cards = half, half_cards
                stolen_coins, stolen_cards = half, half_cards

        # Nerfs don't affect the second coin
        if self.buff == Card.DOUBLE_COIN:
            steps += self.drop_steps(drops[1], multipliers, "Second coin: barrel")
            coins += drops[1].coins
            cards = cards + drops[1].cards

        self.result = TurnResult(drops, int(coins), cards, int(stolen_coins), stolen_cards, steps)
        self.phase = Phase.COLLECT
        return self.result

    #Barrel gold, then what the flags added
    def drop_steps(self, drop, multipliers, label="Barrel"):
        gold = self.board.barrels[drop.barrel - 1].gold
        steps = [Step(f"{label} {drop.barrel}", gold)]
        count = self.flags.count(drop.barrel)
        if count:
            flags = "1 flag" if count == 1 else f"{count} flags"
            rum = " with Rum" if self.buff == Card.RUM else ""
            steps.append(Step(f"{flags} (x{multipliers[count]}{rum})", int(drop.coins) - gold))
        return steps

    def lost_text(self, amount):
        if amount == 0:
            return ""
        return ", 1 card lost" if amount == 1 else f", {amount} cards lost"

    #Pays both players
    def finish_drop(self):
        self.dropper.add_coins(self.result.coins)
        for card in self.result.cards:
            self.dropper.get_card(card)

        self.nerfer.add_coins(self.result.stolen_coins)
        for card in self.result.stolen_cards:
            self.nerfer.get_card(card)

        dropper = self.turn - 1
        self.best_drop[dropper] = max(self.best_drop[dropper], self.result.coins)
        self.end_turn()

    #Discards 1 card from whoever is over the limit
    def discard(self, card):
        self.over_limit().use_card(card)
        self.end_turn()

    #Ends the game at 200 coins, otherwise waits for discards and swaps players
    def end_turn(self):
        if max(self.player1.coins, self.player2.coins) >= WIN_COINS:
            # Player 1 goes first, so player 2 is owed one more turn unless already ahead
            self.last_chance = self.turn == 1 and self.player1.coins >= self.player2.coins
            if not self.last_chance:
                self.phase = Phase.GAME_OVER
                return

        if self.over_limit():
            self.phase = Phase.DISCARD
            return

        self.turns_played += 1
        self.turn = 3 - self.turn
        self.start_turn()

    #Returns the player with the most coins, None for a draw
    #Hijack can push both players past 200 on the same turn
    def winner(self):
        if self.player1.coins == self.player2.coins:
            return None
        return self.player1 if self.player1.coins > self.player2.coins else self.player2
