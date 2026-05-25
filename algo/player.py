from settings import *
import pygame

class Player:
    def __init__(self):
        self.x = 1
        self.y = 1
        self.score = 0

    def move(self, keys, maze, invert=False):
        nx = self.x
        ny = self.y

        # ================= NORMAL CONTROLS =================
        if not invert:
            if keys[pygame.K_LEFT]:
                nx -= 1
            if keys[pygame.K_RIGHT]:
                nx += 1
            if keys[pygame.K_UP]:
                ny -= 1
            if keys[pygame.K_DOWN]:
                ny += 1

        # ================= INVERTED CONTROLS =================
        else:
            if keys[pygame.K_LEFT]:
                nx += 1
            if keys[pygame.K_RIGHT]:
                nx -= 1
            if keys[pygame.K_UP]:
                ny += 1
            if keys[pygame.K_DOWN]:
                ny -= 1

        # ================= COLLISION CHECK =================
        if 0 <= nx < COLS and 0 <= ny < ROWS:
            if maze[ny][nx] == 0:
                self.x = nx
                self.y = ny