import pygame
import random
import math

from settings import *
from maze import generate_maze
from player import Player
from enemy import Enemy
from save import save_game, load_game

pygame.init()

# ================= WINDOW SETUP =================
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Maze Escape Survival ULTRA")

# ================= FONT SETUP =================
FONT = pygame.font.SysFont("Arial", 28)
BIG = pygame.font.SysFont("Arial", 50)
HUGE = pygame.font.SysFont("Arial", 80, bold=True)

title_font = pygame.font.SysFont("impact", 90)
btn_font = pygame.font.SysFont("arialblack", 35)
small_font = pygame.font.SysFont("arial", 22)
mini_font = pygame.font.SysFont("arial", 18)

clock = pygame.time.Clock()

# ================= LOAD SAVED DATA =================
data = load_game()
level = data["level"]
score = data["score"]

# ================= LOAD BACKGROUND IMAGE =================
menu_bg = pygame.image.load("assets/img/menu_bg.jpeg")
menu_bg = pygame.transform.scale(menu_bg, (WIDTH, HEIGHT))

# ================= GAME SETTINGS STORAGE =================
settings_data = {
    "language": "English",
    "music_vol": 100,
    "sfx_vol": 100,
    "mute_all": False,
    "graphics": "HIGH",
    "brightness": 100,
    "wall_theme": "Classic",
    "show_trail": True,
    "show_exit_arrow": True,
    "fullscreen": False,
    "anim_speed": "NORMAL",
    "control_type": "Arrow Keys",
    "sensitivity": "MEDIUM",
    "invert_move": False,
    "auto_move": False,
    "difficulty": "NORMAL"
}

# ================= BUTTON POSITIONS & SIZES =================
start_btn = pygame.Rect(WIDTH//2 - 120, 320, 240, 70)
settings_icon_size = 60
settings_btn = pygame.Rect(WIDTH - 80, 20, settings_icon_size, settings_icon_size)
play_btn = pygame.Rect(WIDTH//2 - 90, HEIGHT - 110, 180, 50)

# Confirmation dialog buttons
yes_btn = pygame.Rect(WIDTH//2 - 110, HEIGHT//2 + 50, 100, 40)
no_btn = pygame.Rect(WIDTH//2 + 10, HEIGHT//2 + 50, 100, 40)

# Difficulty selection options
diff_options = ["EASY", "NORMAL", "HARD"]
diff_boxes = []
selected_diff_index = diff_options.index(settings_data["difficulty"])

# ================= GAME STATE VARIABLES =================
settings_origin = "menu"    # Tracks where we came from before settings
game_state = "menu"         # Current screen: menu / dashboard / game / settings / result
result_state = None         # Win or Lose state
confirm_exit = False        # Show exit confirmation popup

# ================= GAME OBJECTS INITIALIZATION =================
maze = generate_maze()
player = Player()
enemy = Enemy()

# Place collectible coins randomly in maze
coins = []
for _ in range(10):
    while True:
        x = random.randint(1, COLS - 2)
        y = random.randint(1, ROWS - 2)
        if maze[y][x] == 0:
            coins.append((x, y))
            break

exit_x = COLS - 2
exit_y = ROWS - 2
enemy_timer = 0
game_time = 0

# Visual effects variables
confetti = []
alarm_flash = 0

# ================= HELPER FUNCTIONS =================
def draw_settings_icon(surface, rect, color):
    """Draw gear-shaped settings icon"""
    center_x = rect.centerx
    center_y = rect.centery
    radius = rect.width // 2 - 5
    pygame.draw.circle(surface, color, (center_x, center_y), radius, 3)
    pygame.draw.circle(surface, color, (center_x, center_y), radius // 3)
    for angle in range(0, 360, 45):
        rad = math.radians(angle)
        x1 = center_x + (radius + 8) * math.cos(rad)
        y1 = center_y + (radius + 8) * math.sin(rad)
        x2 = center_x + radius * math.cos(rad)
        y2 = center_y + radius * math.sin(rad)
        pygame.draw.line(surface, color, (x1, y1), (x2, y2), 3)

def draw_neon_grid(surface, color=(0, 255, 120), alpha=30):
    """Draw glowing grid background effect"""
    grid_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    grid_color = (*color, alpha)
    for x in range(0, WIDTH, 40):
        pygame.draw.line(grid_surface, grid_color, (x, 0), (x, HEIGHT), 1)
    for y in range(0, HEIGHT, 40):
        pygame.draw.line(grid_surface, grid_color, (0, y), (WIDTH, y), 1)
    surface.blit(grid_surface, (0, 0))

# ================= MAIN GAME LOOP =================
running = True
setting_rects = []

while running:
    clock.tick(FPS)
    game_time += 1

    # ✅ EFFECTS UPDATE: Confetti kapag panalo, Flash kapag talo
    if result_state == "WIN":
        if random.randint(0, 5) == 0:
            confetti.append([random.randint(0, WIDTH), -10, random.randint(2, 6), random.choice([(255,0,0),(0,255,0),(0,0,255),(255,255,0),(255,0,255)])])
        for c in confetti:
            c[1] += c[2]
        confetti = [c for c in confetti if c[1] < HEIGHT]

    if result_state == "LOSE":
        alarm_flash += 1
        if alarm_flash > 20: alarm_flash = 0

    # ================= EVENT HANDLING =================
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            save_game(level, score)
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            # --- Exit Confirmation Popup ---
            if confirm_exit:
                if yes_btn.collidepoint(event.pos):
                    confirm_exit = False
                    game_state = "dashboard"

                if no_btn.collidepoint(event.pos):
                    confirm_exit = False
                    game_state = "game"

            # --- Menu Screen Interactions ---
            elif game_state == "menu":
                if start_btn.collidepoint(event.pos):
                    game_state = "dashboard"
                elif settings_btn.collidepoint(event.pos):
                    game_state = "settings"
                    settings_origin = "menu"

            # --- Dashboard Screen Interactions ---
            elif game_state == "dashboard":
                if play_btn.collidepoint(event.pos):
                    game_state = "game"
                    result_state = None
                    confetti.clear()
                    game_time = 0

                if settings_btn.collidepoint(event.pos):
                    game_state = "settings"
                    settings_origin = "dashboard"

                for i, box in enumerate(diff_boxes):
                    if box.collidepoint(event.pos):
                        selected_diff_index = i
                        settings_data["difficulty"] = diff_options[i]
                        settings_data["anim_speed"] = {"EASY":"SLOW","NORMAL":"NORMAL","HARD":"FAST"}[diff_options[i]]

            # --- Game Screen Interactions ---
            elif game_state == "game":
                if settings_btn.collidepoint(event.pos):
                    game_state = "settings"
                    settings_origin = "game"

            # --- Settings Screen Interactions ---
            elif game_state == "settings":
                exit_sett_btn = pygame.Rect(WIDTH//2 - 60, HEIGHT - 100, 120, 40)
                if exit_sett_btn.collidepoint(event.pos):
                    if settings_origin == "game":
                        confirm_exit = True
                        game_state = None
                    else:
                        game_state = settings_origin

                if settings_origin != "game":
                    for rect, item in setting_rects:
                        if rect.collidepoint(event.pos):
                            clean_value = str(item["value"]).replace("%", "")
                            if clean_value not in item["opt"]:
                                clean_value = item["opt"][0]
                            current_index = item["opt"].index(clean_value)
                            next_index = (current_index + 1) % len(item["opt"])
                            new_val = item["opt"][next_index]
                            key = item["key"]
                            if new_val in ["ON", "OFF"]:
                                settings_data[key] = (new_val == "ON")
                            elif "%" in item["value"]:
                                settings_data[key] = int(new_val)
                            else:
                                settings_data[key] = new_val
                            if key == "fullscreen":
                                if settings_data["fullscreen"]:
                                    WIN = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
                                else:
                                    WIN = pygame.display.set_mode((WIDTH, HEIGHT))

            # --- Result Screen Interactions ---
            elif game_state == "result":
                if result_state == "WIN":
                    nextlevel_btn = pygame.Rect(WIDTH//2 - 100, HEIGHT - 120, 200, 50)
                    if nextlevel_btn.collidepoint(event.pos):
                        level += 1
                        maze = generate_maze()
                        player.x, player.y = 1, 1
                        enemy.x, enemy.y = COLS - 2, 1
                        coins.clear()
                        for _ in range(10):
                            while True:
                                x = random.randint(1, COLS - 2)
                                y = random.randint(1, ROWS - 2)
                                if maze[y][x] == 0:
                                    coins.append((x, y))
                                    break
                        game_state = "game"

                if result_state == "LOSE":
                    retry_btn = pygame.Rect(WIDTH//2 - 100, HEIGHT - 120, 200, 50)
                    if retry_btn.collidepoint(event.pos):
                        maze = generate_maze()
                        player.x, player.y = 1, 1
                        enemy.x, enemy.y = COLS - 2, 1
                        coins.clear()
                        for _ in range(10):
                            while True:
                                x = random.randint(1, COLS - 2)
                                y = random.randint(1, ROWS - 2)
                                if maze[y][x] == 0:
                                    coins.append((x, y))
                                    break
                        game_state = "game"

    # ======================= MENU SCREEN =========================
    if game_state == "menu":
        WIN.blit(menu_bg, (0, 0))
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(150)
        overlay.fill((0, 0, 0))
        WIN.blit(overlay, (0, 0))
        draw_neon_grid(WIN)
        title_text = "MAZE ESCAPE"
        for i in range(6, 0, -2):
            glow = title_font.render(title_text, True, (0, 255, 180))
            glow.set_alpha(40)
            rect = glow.get_rect(center=(WIDTH//2, 170))
            WIN.blit(glow, (rect.x - i, rect.y - i))
            WIN.blit(glow, (rect.x + i, rect.y + i))
        shadow = title_font.render(title_text, True, (0, 0, 0))
        WIN.blit(shadow, shadow.get_rect(center=(WIDTH//2 + 3, 173)))
        main = title_font.render(title_text, True, (0, 255, 200))
        WIN.blit(main, main.get_rect(center=(WIDTH//2, 170)))
        pygame.draw.rect(WIN, (0, 180, 90), start_btn, border_radius=12)
        start_text = btn_font.render("START", True, WHITE)
        WIN.blit(start_text, start_text.get_rect(center=start_btn.center))
        draw_settings_icon(WIN, settings_btn, WHITE)
        pygame.display.update()

    # ===================== SETTINGS SCREEN ======================
    elif game_state == "settings":
        WIN.fill((20, 20, 20))
        title = BIG.render("SETTINGS", True, WHITE)
        WIN.blit(title, (WIDTH//2 - title.get_width()//2, 40))

        if settings_origin != "game":
            settings_items = [
                {"name":"Language","key":"language","value":settings_data["language"],"opt":["English","Tagalog"]},
                {"name":"Music Volume","key":"music_vol","value":f"{settings_data['music_vol']}%","opt":[str(i) for i in range(0,101,25)]},
                {"name":"Brightness","key":"brightness","value":f"{settings_data['brightness']}%","opt":[str(i) for i in range(20,101,20)]},
                {"name":"Fullscreen","key":"fullscreen","value":"ON" if settings_data["fullscreen"] else "OFF","opt":["OFF","ON"]}
            ]
            setting_rects = []
            y = 120
            for item in settings_items:
                txt = small_font.render(f"{item['name']}:", True, WHITE)
                WIN.blit(txt, (70, y))
                val_rect = pygame.Rect(350, y - 5, 180, 30)
                pygame.draw.rect(WIN, (60, 60, 150), val_rect, border_radius=5)
                val_txt = small_font.render(item["value"], True, WHITE)
                WIN.blit(val_txt, val_txt.get_rect(center=val_rect.center))
                setting_rects.append((val_rect, item))
                y += 40

        exit_sett_btn = pygame.Rect(WIDTH//2 - 60, HEIGHT - 100, 120, 40)
        if settings_origin == "game":
            pygame.draw.rect(WIN, (180, 30, 30), exit_sett_btn, border_radius=8)
            exit_text = mini_font.render("EXIT", True, WHITE)
        else:
            pygame.draw.rect(WIN, (30, 100, 180), exit_sett_btn, border_radius=8)
            exit_text = mini_font.render("BACK", True, WHITE)

        WIN.blit(exit_text, exit_text.get_rect(center=exit_sett_btn.center))
        pygame.display.update()

    # ==================== DASHBOARD SCREEN ======================
    elif game_state == "dashboard":
        WIN.blit(menu_bg, (0, 0))
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((15, 15, 15))
        WIN.blit(overlay, (0, 0))
        draw_neon_grid(WIN, alpha=15)
        title = BIG.render("DASHBOARD", True, (0, 255, 255))
        WIN.blit(title, (WIDTH//2 - title.get_width()//2, 30))
        pygame.draw.line(WIN, (0, 255, 255), (50,100), (750,100), 2)

        left_box = pygame.Rect(60, 130, 320, 320)
        pygame.draw.rect(WIN, (0, 255, 255), left_box, 2)
        pygame.draw.rect(WIN, (20, 20, 20), left_box.inflate(-4, -4))
        stat_title = FONT.render("STATISTICS", True, (0, 255, 255))
        WIN.blit(stat_title, (left_box.centerx - stat_title.get_width()//2, 140))
        player_info = [
            f"Best Time: 01:40",
            f"Score: {score}",
            f"Attempts: 12",
            f"Escape Rate: 70%"
        ]
        y_pos = 190
        for info in player_info:
            txt = small_font.render(info, True, WHITE)
            WIN.blit(txt, (80, y_pos))
            y_pos += 45

        right_box = pygame.Rect(420, 130, 320, 320)
        pygame.draw.rect(WIN, (0, 255, 255), right_box, 2)
        pygame.draw.rect(WIN, (20, 20, 20), right_box.inflate(-4, -4))

        lvl_text = small_font.render("LEVEL REACHED:", True, (0, 255, 255))
        WIN.blit(lvl_text, (right_box.x + 25, 150))
        lvl_box = pygame.Rect(right_box.x + 180, 145, 80, 30)
        pygame.draw.rect(WIN, (0, 255, 255), lvl_box, 2)
        pygame.draw.rect(WIN, (20, 20, 20), lvl_box.inflate(-4, -4))
        disp_lvl = level if level > 0 else 0
        lvl_num = small_font.render(f"{disp_lvl}", True, WHITE)
        WIN.blit(lvl_num, lvl_num.get_rect(center=lvl_box.center))

        diff_label = small_font.render("DIFFICULTY:", True, (0, 255, 255))
        WIN.blit(diff_label, (right_box.x + 25, 200))
        diff_boxes.clear()
        box_y = 230
        for i, name in enumerate(diff_options):
            box_color = (0, 255, 255) if i == selected_diff_index else (80, 80, 80)
            bg_color = (0, 120, 120) if i == selected_diff_index else (20, 20, 20)
            dbox = pygame.Rect(right_box.x + 25, box_y, 260, 35)
            pygame.draw.rect(WIN, box_color, dbox, 2)
            pygame.draw.rect(WIN, bg_color, dbox.inflate(-4, -4))
            txt = mini_font.render(name, True, WHITE)
            WIN.blit(txt, txt.get_rect(center=dbox.center))
            diff_boxes.append(dbox)
            box_y += 45

        draw_settings_icon(WIN, settings_btn, WHITE)

        pygame.draw.rect(WIN, (0, 255, 120), play_btn, border_radius=8)
        play_text = mini_font.render("START", True, BLACK)
        WIN.blit(play_text, play_text.get_rect(center=play_btn.center))

        pygame.display.update()

    # ======================= GAME SCREEN =========================
    elif game_state == "game":
        WIN.fill(BLACK)
        keys = pygame.key.get_pressed()
        player.move(keys, maze, invert=settings_data["invert_move"])
        enemy_timer += 1
        speed_val = {"EASY":8, "NORMAL":5, "HARD":2}[settings_data["difficulty"]]
        if enemy_timer > speed_val:
            enemy.move(maze, player)
            enemy_timer = 0

        for c in coins[:]:
            if (player.x, player.y) == c:
                coins.remove(c)
                score += 10

        wall_color = {"Classic":GRAY,"Dark":(40,40,40),"Neon":(0,255,200)}[settings_data["wall_theme"]]
        for y in range(ROWS):
            for x in range(COLS):
                if maze[y][x] == 1:
                    pygame.draw.rect(WIN, wall_color, (x * CELL, y * CELL, CELL, CELL))

        for c in coins:
            pygame.draw.circle(WIN, YELLOW, (c[0]*CELL + 20, c[1]*CELL + 20), 6)

        pygame.draw.rect(WIN, GREEN, (exit_x*CELL, exit_y*CELL, CELL, CELL))
        if settings_data["show_exit_arrow"]:
            arrow = FONT.render("EXIT", True, WHITE)
            WIN.blit(arrow, (exit_x*CELL - 10, exit_y*CELL - 30))

        pygame.draw.rect(WIN, BLUE, (player.x*CELL, player.y*CELL, CELL, CELL))
        pygame.draw.rect(WIN, RED, (enemy.x*CELL, enemy.y*CELL, CELL, CELL))

        # ✅ CHECK KUNG PANALO O TALO -> LILIPAT SA RESULT SCREEN
        if (player.x, player.y) == (exit_x, exit_y):
            result_state = "WIN"
            game_state = "result"

        if (player.x, player.y) == (enemy.x, enemy.y):
            result_state = "LOSE"
            game_state = "result"

        ui = FONT.render(f"Level: {level}   Score: {score}   Time: {game_time//60:02d}:{game_time%60:02d}", True, WHITE)
        WIN.blit(ui, (10, 10))
        draw_settings_icon(WIN, settings_btn, WHITE)
        pygame.display.update()

    # ===================== RESULT SCREEN =====================
    elif game_state == "result":
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0,0,0))
        WIN.blit(overlay, (0,0))

        # ✅ SCREEN KAPAG NANALO
        if result_state == "WIN":
            pygame.draw.rect(WIN, (0,255,120), (WIDTH//2-220, HEIGHT//2-100, 440, 120), 5)
            win_text = HUGE.render("YOU WIN!", True, (0,255,120))
            WIN.blit(win_text, win_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 40)))
            for c in confetti:
                pygame.draw.circle(WIN, c[3], (c[0], c[1]), 4)
            nextlevel_btn = pygame.Rect(WIDTH//2 - 100, HEIGHT - 120, 200, 50)
            pygame.draw.rect(WIN, (0,255,120), nextlevel_btn, border_radius=10)
            nxt_txt = btn_font.render("NEXT LEVEL", True, BLACK)
            WIN.blit(nxt_txt, nxt_txt.get_rect(center=nextlevel_btn.center))

        # ✅ SCREEN KAPAG NATALO
        elif result_state == "LOSE":
            flash_color = (255,0,0) if alarm_flash < 10 else (255,200,0)
            pygame.draw.rect(WIN, flash_color, (WIDTH//2-220, HEIGHT//2-100, 440, 120), 5)
            lose_text = HUGE.render("YOU LOSE!", True, flash_color)
            WIN.blit(lose_text, lose_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 40)))
            retry_btn = pygame.Rect(WIDTH//2 - 100, HEIGHT - 120, 200, 50)
            pygame.draw.rect(WIN, (255,50,50), retry_btn, border_radius=10)
            ret_txt = btn_font.render("RETRY", True, BLACK)
            WIN.blit(ret_txt, ret_txt.get_rect(center=retry_btn.center))

        pygame.display.update()

    # ===================== CONFIRMATION EXIT POPUP =====================
    if confirm_exit:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(220)
        overlay.fill((0,0,0))
        WIN.blit(overlay, (0,0))

        ask_text = BIG.render("Do you want to exit the game?", True, WHITE)
        WIN.blit(ask_text, ask_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 20)))

        pygame.draw.rect(WIN, (0,200,0), yes_btn, border_radius=8)
        yes_text = small_font.render("YES", True, WHITE)
        WIN.blit(yes_text, yes_text.get_rect(center=yes_btn.center))

        pygame.draw.rect(WIN, (200,0,0), no_btn, border_radius=8)
        no_text = small_font.render("NO", True, WHITE)
        WIN.blit(no_text, no_text.get_rect(center=no_btn.center))

        pygame.display.update()

# Quit game properly
pygame.quit()