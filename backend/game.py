#Sample game
from backend.player import *
from backend.board import *

game = Board()
for x in range(10):
  print(game.run(3, [3,3,3]))

