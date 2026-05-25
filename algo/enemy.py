from settings import *
import random

class Enemy:
    def __init__(self):
        self.x = COLS - 2
        self.y = 1

    def move(self, maze, player):
        # current position
        x = self.x
        y = self.y

        # player position
        px = player.x
        py = player.y

        # possible moves
        moves = []

        # LEFT
        if x > 0 and maze[y][x - 1] == 0:
            moves.append((-1, 0))
        # RIGHT
        if x < COLS - 1 and maze[y][x + 1] == 0:
            moves.append((1, 0))
        # UP
        if y > 0 and maze[y - 1][x] == 0:
            moves.append((0, -1))
        # DOWN
        if y < ROWS - 1 and maze[y + 1][x] == 0:
            moves.append((0, 1))

        # ================= SIMPLE CHASE AI =================
        best_move = None
        min_dist = float("inf")

        for mx, my in moves:
            nx = x + mx
            ny = y + my
            dist = abs(nx - px) + abs(ny - py)

            if dist < min_dist:
                min_dist = dist
                best_move = (mx, my)

        # ================= MOVE =================
        if best_move:
            self.x += best_move[0]
            self.y += best_move[1]
        # fallback random move (if stuck)
        elif moves:
            mx, my = random.choice(moves)
            self.x += mx
            self.y += my