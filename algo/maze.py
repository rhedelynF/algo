from settings import *
import random

maze = []

def generate_maze():
    global maze
    maze = [[1 for _ in range(COLS)] for _ in range(ROWS)]

    def dfs(x, y):
        maze[y][x] = 0
        dirs = [(2,0), (-2,0), (0,2), (0,-2)]
        random.shuffle(dirs)

        for dx, dy in dirs:
            nx, ny = x + dx, y + dy
            if 1 <= nx < COLS-1 and 1 <= ny < ROWS-1:
                if maze[ny][nx] == 1:
                    maze[y + dy//2][x + dx//2] = 0
                    dfs(nx, ny)

    dfs(1,1)
    return maze