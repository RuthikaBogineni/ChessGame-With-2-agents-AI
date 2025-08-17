import pygame
import random
import heapq

pygame.init()

# Constants
WIDTH, HEIGHT = 600, 600
ROWS, COLS = 8, 8
SQUARE_SIZE = WIDTH // COLS

# Colors
WHITE = (255, 255, 255)
BROWN_LIGHT = (240, 217, 181)
BROWN_DARK = (181, 136, 99)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

FPS = 60
font = pygame.font.SysFont(None, 36)

win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Mini Chess Game with A* AI")

# Game Variables
board = [[None for _ in range(COLS)] for _ in range(ROWS)]
user_king_pos = (7, 4)
user_boat_pos = (7, 0)
system_king_pos = (0, 4)

board[user_king_pos[0]][user_king_pos[1]] = ('user_king', GREEN)
board[user_boat_pos[0]][user_boat_pos[1]] = ('user_boat', BLUE)
board[system_king_pos[0]][system_king_pos[1]] = ('system_king', RED)

selected_piece = None
points = 1000
game_over = False
game_result = ""
possible_moves = []

COSTS = {'user_king': 10, 'user_boat': 20}
DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]

def draw_board():
    win.fill(WHITE)
    for row in range(ROWS):
        for col in range(COLS):
            rect = pygame.Rect(col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)
            color = BROWN_LIGHT if (row + col) % 2 == 0 else BROWN_DARK
            pygame.draw.rect(win, color, rect)
            pygame.draw.rect(win, BLACK, rect, 2)

            if (row, col) in possible_moves:
                pygame.draw.rect(win, YELLOW, rect, 4)

            piece = board[row][col]
            if piece:
                pygame.draw.circle(win, piece[1], rect.center, SQUARE_SIZE // 3)

    point_text = font.render(f"Points: {points}", True, BLACK)
    win.blit(point_text, (10, 10))
    pygame.display.update()

def in_bounds(r, c):
    return 0 <= r < ROWS and 0 <= c < COLS

def is_valid_move(piece, start, end):
    sr, sc = start
    er, ec = end
    if not in_bounds(er, ec):
        return False
    if board[er][ec] and board[er][ec][0] not in ['system_king']:
        return False
    if piece == 'user_king':
        return abs(sr - er) <= 1 and abs(sc - ec) <= 1
    elif piece == 'user_boat':
        if sr == er:
            step = 1 if ec > sc else -1
            for c in range(sc + step, ec, step):
                if board[sr][c]:
                    return False
            return True
        elif sc == ec:
            step = 1 if er > sr else -1
            for r in range(sr + step, er, step):
                if board[r][sc]:
                    return False
            return True
    return False

def get_possible_moves(piece, pos):
    moves = []
    for r in range(ROWS):
        for c in range(COLS):
            if is_valid_move(piece, pos, (r, c)):
                moves.append((r, c))
    return moves

def move_piece(piece, start, end):
    global points, system_king_pos, user_king_pos, user_boat_pos, game_over, game_result
    sr, sc = start
    er, ec = end
    if not is_valid_move(piece, start, end):
        return False

    if board[er][ec] and board[er][ec][0] == 'system_king':
        points += 100
        system_king_pos = None
        game_result = "You Win!"
        game_over = True

    board[er][ec] = board[sr][sc]
    board[sr][sc] = None

    if piece == 'user_king':
        user_king_pos = (er, ec)
    elif piece == 'user_boat':
        user_boat_pos = (er, ec)

    points -= COSTS[piece]
    return True

def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def reconstruct_path(came_from, current):
    path = []
    while current in came_from:
        path.append(current)
        current = came_from[current]
    path.reverse()
    return path

def a_star_path(start, goal):
    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {}
    g_score = {start: 0}
    f_score = {start: heuristic(start, goal)}

    while open_set:
        current = heapq.heappop(open_set)[1]
        if current == goal:
            return reconstruct_path(came_from, current)

        for dr, dc in DIRS:
            neighbor = (current[0] + dr, current[1] + dc)
            if not in_bounds(*neighbor):
                continue
            if board[neighbor[0]][neighbor[1]] and board[neighbor[0]][neighbor[1]][0] in ['user_boat']:
                continue
            tentative_g = g_score[current] + 1
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score[neighbor] = tentative_g + heuristic(neighbor, goal)
                heapq.heappush(open_set, (f_score[neighbor], neighbor))
    return []

def ai_move():
    global system_king_pos, points, game_over, game_result
    if not system_king_pos:
        return
    path = a_star_path(system_king_pos, user_king_pos)
    if path:
        next_move = path[0]
        board[system_king_pos[0]][system_king_pos[1]] = None
        board[next_move[0]][next_move[1]] = ('system_king', RED)
        system_king_pos = next_move
        if system_king_pos == user_king_pos:
            points -= 100
            game_result = "You Lost!"
            game_over = True

def draw_game_over():
    win.fill(WHITE)
    text1 = font.render(game_result, True, BLACK)
    text2 = font.render(f"Final Points: {points}", True, BLACK)
    retry_button = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 20, 80, 40)
    exit_button = pygame.Rect(WIDTH // 2 + 20, HEIGHT // 2 + 20, 80, 40)
    pygame.draw.rect(win, GREEN, retry_button)
    pygame.draw.rect(win, RED, exit_button)
    retry_text = font.render("Retry", True, WHITE)
    exit_text = font.render("Exit", True, WHITE)
    win.blit(text1, (WIDTH // 2 - text1.get_width() // 2, HEIGHT // 2 - 60))
    win.blit(text2, (WIDTH // 2 - text2.get_width() // 2, HEIGHT // 2 - 30))
    win.blit(retry_text, (retry_button.centerx - retry_text.get_width() // 2, retry_button.centery - retry_text.get_height() // 2))
    win.blit(exit_text, (exit_button.centerx - exit_text.get_width() // 2, exit_button.centery - exit_text.get_height() // 2))
    pygame.display.update()
    return retry_button, exit_button

def reset_game():
    global board, points, selected_piece, user_king_pos, user_boat_pos, system_king_pos
    global game_over, game_result, possible_moves
    points = 1000
    selected_piece = None
    game_over = False
    game_result = ""
    possible_moves = []
    user_king_pos = (random.randint(0, ROWS - 1), random.randint(0, COLS - 1))
    user_boat_pos = (random.randint(0, ROWS - 1), random.randint(0, COLS - 1))
    system_king_pos = (random.randint(0, ROWS - 1), random.randint(0, COLS - 1))
    while user_king_pos == user_boat_pos or user_king_pos == system_king_pos or user_boat_pos == system_king_pos:
        user_king_pos = (random.randint(0, ROWS - 1), random.randint(0, COLS - 1))
        user_boat_pos = (random.randint(0, ROWS - 1), random.randint(0, COLS - 1))
        system_king_pos = (random.randint(0, ROWS - 1), random.randint(0, COLS - 1))
    board = [[None for _ in range(COLS)] for _ in range(ROWS)]
    board[user_king_pos[0]][user_king_pos[1]] = ('user_king', GREEN)
    board[user_boat_pos[0]][user_boat_pos[1]] = ('user_boat', BLUE)
    board[system_king_pos[0]][system_king_pos[1]] = ('system_king', RED)

clock = pygame.time.Clock()
running = True
while running:
    clock.tick(FPS)
    if game_over:
        retry_button, exit_button = draw_game_over()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                if retry_button.collidepoint(mouse_x, mouse_y):
                    reset_game()
                elif exit_button.collidepoint(mouse_x, mouse_y):
                    running = False
        continue
    draw_board()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            x, y = pygame.mouse.get_pos()
            row, col = y // SQUARE_SIZE, x // SQUARE_SIZE
            if selected_piece:
                if move_piece(selected_piece[0], selected_piece[1], (row, col)):
                    ai_move()
                selected_piece = None
                possible_moves = []
            elif board[row][col] and board[row][col][0] in ['user_king', 'user_boat']:
                selected_piece = (board[row][col][0], (row, col))
                possible_moves = get_possible_moves(selected_piece[0], selected_piece[1])

pygame.quit()