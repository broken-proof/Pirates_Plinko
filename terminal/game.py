#Terminal version of the game
from backend.player import *
from backend.board import *

class Game():
    def __init__(self):
        self.player1 = Player()
        self.player2 = Player()
        self.turn = 1
        self.board = Board()
        self.used_cards = []
        self.buff = None
        self.nerf = None
        self.drop_spot = None
        self.flags = []

        self.dropper = None
        self.nerfer = None

        self.lightning_strike = None
        
    def use_card(self, carder):
        if carder == self.dropper:
            print("Dropper's cards:")
            for card in carder.buffs:
                print(card.name, "x", carder.buffs[card])
        else:
            print("Nerfer's cards:")
            for card in carder.nerfs:
                print(card.name, "x", carder.nerfs[card])
        
        used_card = input("card to use (Enter to skip): ")
        if used_card != "":
            if carder == self.dropper:
                self.buff = carder.use_card(Card[used_card])
            else:
                self.nerf = carder.use_card(Card[used_card])

            if Card[used_card] == Card.LIGHTNING_STRIKE:
                self.lightning_strike = int(input("Which barrel to strike(1-9): "))

            self.used_cards.append(used_card)


    def place_flag(self):
        self.drop_spot = int(input("Drop spot (1-5): "))
        num_flags = 3

        match self.buff:
            case Card.FOURTH_FLAG:
                num_flags = 4

        for i in range(num_flags):
            self.flags.append(int(input("Flag barrel (1-9): ")))

    def nerf_flags(self):
        match self.nerf:
            case Card.CHOP_CHOP:
                print("Flags:", self.flags)
                remove_flag = int(input("Which flag to remove: "))
                self.flags.remove(remove_flag)

            case Card.CURRENT:
                direction = input("Which direction to push flags(Left/Right): ")
                if direction.strip().lower() == "left":
                    for i in range(len(self.flags)):
                        self.flags[i] = max(1, self.flags[i] - 1)

                elif direction.strip().lower() == "right":
                    for i in range(len(self.flags)):
                        self.flags[i] = min(9, self.flags[i] + 1)

            case Card.WHIRLPOOL:
                print("Randomizing coin drop location...")
                self.drop_spot = random.randint(1, 5)
                print(f"New drop spot is {self.drop_spot}")

    def result(self):
        #Buffs that affect before results
        match self.buff:
            case Card.RUM:
                #Each flag count moves up one level, capped at 3.5
                self.board.flag_multipliers = {0: 1, 1: 2.5, 2: 3, 3: 3.5, 4: 3.5}

        #Calculate result
        result = self.board.run(self.drop_spot, self.flags)

        #Buffs that affect after results
        match self.buff:
            case Card.SAFETY_NET:
                if result.barrel not in self.flags:
                    result.coins += 3

            case Card.SECOND_CHANCE:
                #Drops again and keeps the better one
                result2 = self.board.run(self.drop_spot, self.flags)
                print("First drop:", result.coins, "coins | Second drop:", result2.coins, "coins")
                if result2.coins > result.coins:
                    result = result2

            case Card.DOUBLE_COIN:
                result2 = self.board.run(self.drop_spot, self.flags)
                self.dropper.add_coins(result2.coins)
                print("Second coin landed in barrel", result2.barrel, "for", result2.coins, "coins")
                for card in result2.cards:
                    self.dropper.get_card(card)
                    print("Won card:", card.name)

        match self.nerf:
            case Card.BARNACLES:
                if result.barrel in self.flags:
                    result.coins = max(0, result.coins - 3) #Clamp so that you dont lose coins unless we want that idk

            case Card.LIGHTNING_STRIKE:
                if result.barrel == self.lightning_strike:
                    result.coins //= 2

                    result.cards = result.cards[0:(len(result.cards) // 2)]
                self.lightning_strike = None

            case Card.HIJACK:
                result.coins //= 2
                result.cards = result.cards[0:(len(result.cards) // 2)]

                self.nerfer.add_coins(result.coins)
                print("Stole", result.coins, "coins")

                for card in result.cards:
                    self.nerfer.get_card(card)
                    print("Stole card:", card.name)

        #Apply completed result to player
        self.dropper.add_coins(result.coins)
        print("Landed in barrel", result.barrel, "for", result.coins, "coins")
        for card in result.cards:
            self.dropper.get_card(card)
            print("Won card:", card.name)

        #Reset 
        self.board.flag_multipliers = {0: 1, 1: 2, 2: 2.5, 3: 3, 4: 3.5}
        

    #Discards down to 3 cards (buffs and nerfs combined)
    def discard(self, name, player):
        while sum(player.buffs.values()) + sum(player.nerfs.values()) > 3:
            print(name, "has too many cards:")
            for card in player.buffs:
                print(card.name, "x", player.buffs[card])
            for card in player.nerfs:
                print(card.name, "x", player.nerfs[card])
            player.use_card(Card[input("card to discard: ")])

    #One player drops, the other can nerf
    def run_turn(self):
        #Clear last turn's cards and flags
        self.buff = None
        self.nerf = None
        self.flags = []

        if self.turn == 1:
            self.dropper = self.player1
            self.nerfer = self.player2
            print("\n--- Player 1 drops ---")
        else:
            self.dropper = self.player2
            self.nerfer = self.player1
            print("\n--- Player 2 drops ---")

        # Buff
        self.use_card(self.dropper)

        # Aim
        self.place_flag()

        # Nerf
        if self.buff == Card.ARMOURED_SHIP:
            print("Nerf blocked by armoured ship")
        else:
            self.use_card(self.nerfer)

        #If nerf affects aim
        self.nerf_flags()

        # Drop and collect
        self.result()

        # Hand limit (nerfer can gain cards from hijack)
        self.discard("Dropper", self.dropper)
        self.discard("Nerfer", self.nerfer)

        # Swap players
        if self.turn == 1:
            self.turn = 2
        else:
            self.turn = 1

    #Plays the whole game, 8 drops each
    def run(self):
        for i in range(16):
            print("Player 1:", self.player1.coins, "| Player 2:", self.player2.coins)
            self.run_turn()

        print("\nCards used:", self.used_cards)
        if self.player1.coins > self.player2.coins:
            print("Player 1 wins!")
        elif self.player2.coins > self.player1.coins:
            print("Player 2 wins!")
        else:
            print("Draw!")


if __name__ == "__main__":
    game = Game()
    game.run()
