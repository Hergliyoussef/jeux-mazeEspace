import pygame
import sys
import heapq

# ==================================================
# CONFIGURATION
# ==================================================
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 600
CELL_SIZE = 30
COLS = SCREEN_WIDTH // CELL_SIZE
ROWS = SCREEN_HEIGHT // CELL_SIZE

AI_DELAY = 200  # vitesse de l'IA en millisecondes

# ==================================================
# COULEURS
# ==================================================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
GRAY = (180, 180, 180)
DARK_GRAY = (120, 120, 120)

# ==================================================
# CARTE
# ==================================================
GRID_MAP = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,1,0,1,0,1,1,1,1,1,0,1,1,1,1,0,1],
    [1,0,1,0,0,0,0,0,0,0,0,0,1,0,0,0,0,1,0,1],
    [1,0,1,0,1,1,1,1,1,1,1,0,1,1,1,1,0,1,0,1],
    [1,0,0,0,1,0,0,0,0,0,0,0,0,0,0,1,0,0,0,1],
    [1,1,1,0,1,1,1,1,1,0,1,1,1,1,0,1,0,1,1,1],
    [1,0,0,0,0,0,1,0,0,0,0,0,0,1,0,1,0,0,0,1],
    [1,0,1,1,1,0,1,0,1,1,1,1,0,1,0,1,1,1,0,1],
    [1,0,0,0,1,0,0,0,1,0,0,0,0,1,0,0,0,0,0,1],
    [1,1,1,0,1,1,1,0,1,0,1,1,0,1,1,1,1,1,0,1],
    [1,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,1,0,1,0,1,0,1,0,1,1,1,1,1,1,0,1],
    [1,0,0,0,1,0,0,0,1,0,1,0,0,0,0,0,0,1,0,1],
    [1,0,1,1,1,1,1,1,1,0,1,1,1,1,1,1,0,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,1],
    [1,0,1,1,1,1,1,0,1,1,1,1,1,0,1,1,1,1,0,1],
    [1,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,0,1],
    [1,1,1,1,1,0,1,1,1,1,1,0,1,1,1,1,1,0,1,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
]

# ==================================================
# PYGAME INIT
# ==================================================
pygame.init()
pygame.mixer.init()

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Maze Space")
clock = pygame.time.Clock()

font = pygame.font.SysFont(None, 48)
small_font = pygame.font.SysFont(None, 36)

win_sound = pygame.mixer.Sound("win.wav")
lose_sound = pygame.mixer.Sound("lose.wav")

# ==================================================
# JEU
# ==================================================
goal_pos = [17, 18]
GRID_MAP[goal_pos[1]][goal_pos[0]] = 0

button_rect = pygame.Rect(200, 320, 200, 50)

def reset_game():
    global player_pos, ai_pos, game_state, last_ai_move
    player_pos = [1, 1]
    ai_pos = [18, 1]
    game_state = "PLAY"
    last_ai_move = 0

# ==================================================
# DESSIN
# ==================================================
def draw_grid():
    for y in range(ROWS):
        for x in range(COLS):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if GRID_MAP[y][x] == 1:
                pygame.draw.rect(screen, BLACK, rect)
            else:
                pygame.draw.rect(screen, WHITE, rect)
                pygame.draw.rect(screen, (200, 200, 200), rect, 1)

def draw_entities():
    pygame.draw.rect(screen, GREEN, (*map(lambda v: v * CELL_SIZE, goal_pos), CELL_SIZE, CELL_SIZE))
    pygame.draw.rect(screen, BLUE, (*map(lambda v: v * CELL_SIZE, player_pos), CELL_SIZE, CELL_SIZE))
    pygame.draw.rect(screen, RED, (*map(lambda v: v * CELL_SIZE, ai_pos), CELL_SIZE, CELL_SIZE))

def draw_message(text, color):
    msg = font.render(text, True, color)
    screen.blit(msg, msg.get_rect(center=(SCREEN_WIDTH // 2, 260)))

def draw_button():
    pygame.draw.rect(screen, GRAY, button_rect)
    pygame.draw.rect(screen, DARK_GRAY, button_rect, 2)
    text = small_font.render("REJOUER", True, BLACK)
    screen.blit(text, text.get_rect(center=button_rect.center))

# ==================================================
# LOGIQUE
# ==================================================
def move_player(dx, dy):
    x, y = player_pos[0] + dx, player_pos[1] + dy
    if 0 <= x < COLS and 0 <= y < ROWS and GRID_MAP[y][x] == 0:
        player_pos[:] = [x, y]

def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def neighbors(pos):
    x, y = pos
    for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
        nx, ny = x + dx, y + dy
        if 0 <= nx < COLS and 0 <= ny < ROWS and GRID_MAP[ny][nx] == 0:
            yield (nx, ny)

def astar(start, goal):
    open_set = [(0, tuple(start))]
    came_from = {}
    g_score = {tuple(start): 0}

    while open_set:
        _, current = heapq.heappop(open_set)

        if current == tuple(goal):
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            return path[::-1]

        for n in neighbors(current):
            tentative_g = g_score[current] + 1
            if n not in g_score or tentative_g < g_score[n]:
                g_score[n] = tentative_g
                f = tentative_g + heuristic(n, goal)
                heapq.heappush(open_set, (f, n))
                came_from[n] = current
    return []

def move_ai():
    path = astar(ai_pos, player_pos)
    if path:
        ai_pos[:] = path[0]

# ==================================================
# BOUCLE PRINCIPALE
# ==================================================
reset_game()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if game_state == "PLAY" and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT: move_player(-1, 0)
            if event.key == pygame.K_RIGHT: move_player(1, 0)
            if event.key == pygame.K_UP: move_player(0, -1)
            if event.key == pygame.K_DOWN: move_player(0, 1)

        if game_state != "PLAY" and event.type == pygame.MOUSEBUTTONDOWN:
            if button_rect.collidepoint(event.pos):
                reset_game()

    if game_state == "PLAY":
        if pygame.time.get_ticks() - last_ai_move > AI_DELAY:
            move_ai()
            last_ai_move = pygame.time.get_ticks()

        if ai_pos == player_pos:
            game_state = "LOSE"
            lose_sound.play()

        if player_pos == goal_pos:
            game_state = "WIN"
            win_sound.play()

    screen.fill(WHITE)
    draw_grid()
    draw_entities()

    if game_state == "WIN":
        draw_message("VICTOIRE !", (0, 150, 0))
        draw_button()
    elif game_state == "LOSE":
        draw_message("GAME OVER", (200, 0, 0))
        draw_button()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
