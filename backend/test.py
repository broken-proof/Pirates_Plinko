from backend.game import *
testGame = Game()
while (testGame.player1.coins < 50 and testGame.player2.coins < 50): 
  testGame.run_turn()