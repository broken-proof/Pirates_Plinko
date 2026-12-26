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

  #One player drops, the other can nerf
  def run_turn(self):
    if self.turn == 1:
      dropper = self.player1
      nerfer = self.player2
      print("\n--- Player 1 drops ---")
    else:
      dropper = self.player2
      nerfer = self.player1
      print("\n--- Player 2 drops ---")

    # Buff
    print("Dropper's cards:")
    for card in dropper.cards:
      print(card.name, "x", dropper.cards[card])
    buff = input("Buff to use (Enter to skip): ")
    if buff != "":
      dropper.use_card(Card[buff])
      self.used_cards.append(buff)

    # Aim
    spot = int(input("Drop spot (1-5): "))
    flags = []
    for i in range(3):
      flags.append(int(input("Flag barrel (1-9): ")))

    # Nerf
    print("Nerfer's cards:")
    for card in nerfer.cards:
      print(card.name, "x", nerfer.cards[card])
    nerf = input("Nerf to use (Enter to skip): ")
    if nerf != "":
      nerfer.use_card(Card[nerf])
      self.used_cards.append(nerf)

    # Drop and collect
    result = self.board.run(spot, flags)
    dropper.add_coins(result.coins)
    print("Landed in barrel", result.barrel, "for", result.coins, "coins")
    for card in result.cards:
      dropper.get_card(card)
      print("Won card:", card.name)
    
    # Swap players
    if self.turn == 1:
      self.turn = 2
    else:
      self.turn = 1

  #Plays the whole game, 8 drops each
  def run(self):
    for i in range(16):
      self.run_turn()
      print("Player 1:", self.player1.coins, "| Player 2:", self.player2.coins)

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
