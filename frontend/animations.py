from config import *

#Moves one coin along a list of points: drop spot, 4 pegs, barrel
class CoinAnimation:
    def __init__(self, points, delay=0):
        self.points = points
        self.time = -delay # Seconds since it was dropped, negative while waiting

    #dt is the seconds since the last frame, so speed doesn't depend on FPS
    def update(self, dt):
        self.time += dt

    def is_done(self):
        return self.time >= (len(self.points) - 1) * COIN_STEP_TIME

    def position(self):
        if self.time <= 0:
            return self.points[0]
        if self.is_done():
            return self.points[-1]

        step = int(self.time / COIN_STEP_TIME)
        t = self.time / COIN_STEP_TIME - step # 0 to 1 between two points
        x1, y1 = self.points[step]
        x2, y2 = self.points[step + 1]

        # Hops up off each peg, then speeds up as it falls
        hop = COIN_HOP if step > 0 else 0
        x = x1 + (x2 - x1) * t
        y = y1 + (y2 - y1) * t * t - hop * 4 * t * (1 - t)
        return x, y
