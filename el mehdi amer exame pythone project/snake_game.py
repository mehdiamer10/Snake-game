import math
import random
import struct
import sys

import pygame

pygame.mixer.pre_init(44100, -16, 1, 512)
pygame.init()

WIDTH, HEIGHT = 600, 600
CELL_SIZE = 20
GRID_WIDTH = WIDTH // CELL_SIZE
GRID_HEIGHT = HEIGHT // CELL_SIZE

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Adventure")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 32)
small_font = pygame.font.SysFont("Arial", 24)

WHITE = (245, 245, 245)
BLACK = (12, 12, 12)
GREEN = (32, 180, 32)
DARK_GREEN = (18, 120, 18)
RED = (220, 40, 40)
YELLOW = (255, 220, 80)
BLUE = (40, 170, 240)
LARGE_FOOD_COLOR = (255, 100, 100)
LARGE_FOOD_BORDER = (245, 230, 90)
GRAY = (80, 80, 90)
SNAKE_COLOR_OPTIONS = [
    ((32, 180, 32), "Green"),
    ((240, 130, 0), "Orange"),
    ((145, 40, 190), "Purple"),
    ((40, 200, 180), "Cyan"),
    ((220, 30, 120), "Pink"),
]
snake_color_index = 0
STAGE_COLORS = [
    (10, 20, 40),
    (18, 40, 10),
    (40, 18, 18),
    (18, 28, 48),
    (30, 18, 35),
    (45, 20, 15),
]
LEVEL_NAMES = [
    "Green Meadow",
    "Deep Woods",
    "Rocky Ridge",
    "Ice Path",
    "Night Mist",
    "Lava Run",
]
LEVEL_THRESHOLDS = [0, 5, 10, 16, 24, 34]


def draw_text(text, font, color, surface, x, y):
    rendered = font.render(text, True, color)
    rect = rendered.get_rect()
    rect.center = (x, y)
    surface.blit(rendered, rect)


def draw_panel(rect, color=(30, 30, 45), border_color=(90, 90, 110)):
    pygame.draw.rect(screen, color, rect, border_radius=18)
    pygame.draw.rect(screen, border_color, rect, 2, border_radius=18)


def draw_menu_background():
    screen.fill((15, 18, 35))
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for i in range(30):
        alpha = max(0, 20 - i)
        pygame.draw.circle(
            overlay,
            (80, 120, 220, alpha),
            (WIDTH // 2, HEIGHT // 2),
            260 - i * 8,
            2,
        )
    screen.blit(overlay, (0, 0))


def random_position(exclude):
    while True:
        position = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
        if position not in exclude:
            return position


def create_eat_sound():
    try:
        sample_rate = 44100
        length = 0.18
        amplitude = 14000
        frames = []
        for i in range(int(sample_rate * length)):
            t = i / sample_rate
            tone = math.sin(2 * math.pi * 880 * t)
            tone += 0.5 * math.sin(2 * math.pi * 1320 * t)
            tone *= (1.0 - t / length)
            frames.append(struct.pack('<h', int(amplitude * tone)))
        sound_buffer = b''.join(frames)
        return pygame.mixer.Sound(buffer=sound_buffer)
    except pygame.error:
        return None


def create_lose_sound():
    try:
        sample_rate = 44100
        length = 0.25
        amplitude = 16000
        frames = []
        for i in range(int(sample_rate * length)):
            t = i / sample_rate
            tone = 0.7 * math.sin(2 * math.pi * (660 - 400 * (t / length)) * t)
            tone += 0.3 * math.sin(2 * math.pi * (330 - 220 * (t / length)) * t)
            tone *= (1.0 - t / length)
            frames.append(struct.pack('<h', int(amplitude * tone)))
        sound_buffer = b''.join(frames)
        return pygame.mixer.Sound(buffer=sound_buffer)
    except pygame.error:
        return None


def draw_grid():
    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(screen, (30, 30, 40), (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(screen, (30, 30, 40), (0, y), (WIDTH, y))


def draw_snake(snake, direction, snake_color):
    for idx, (x, y) in enumerate(snake):
        center = (x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + CELL_SIZE // 2)
        radius = CELL_SIZE // 2 - 2
        if idx == 0:
            pygame.draw.circle(screen, snake_color, center, radius)
            pygame.draw.circle(screen, BLACK, center, radius, 2)
            eye_offset = 6
            if direction == (1, 0):
                eye_pos = [(center[0] + eye_offset, center[1] - 5), (center[0] + eye_offset, center[1] + 5)]
            elif direction == (-1, 0):
                eye_pos = [(center[0] - eye_offset, center[1] - 5), (center[0] - eye_offset, center[1] + 5)]
            elif direction == (0, 1):
                eye_pos = [(center[0] - 5, center[1] + eye_offset), (center[0] + 5, center[1] + eye_offset)]
            else:
                eye_pos = [(center[0] - 5, center[1] - eye_offset), (center[0] + 5, center[1] - eye_offset)]
            for eye in eye_pos:
                pygame.draw.circle(screen, WHITE, eye, 3)
                pygame.draw.circle(screen, BLACK, eye, 1)
        else:
            pygame.draw.circle(screen, snake_color, center, radius)
            pygame.draw.circle(screen, DARK_GREEN, center, radius - 3)
            pygame.draw.circle(screen, BLACK, center, radius, 1)


def draw_food(position):
    x, y = position
    center = (x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + CELL_SIZE // 2)
    pygame.draw.circle(screen, RED, center, CELL_SIZE // 2 - 3)
    pygame.draw.circle(screen, YELLOW, (center[0] - 4, center[1] - 5), 4)
    pygame.draw.line(screen, DARK_GREEN, (center[0] + 3, center[1] - 8), (center[0] + 8, center[1] - 13), 3)


def draw_large_food(position):
    x, y = position
    center = (x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + CELL_SIZE // 2)
    pygame.draw.circle(screen, LARGE_FOOD_COLOR, center, CELL_SIZE // 2)
    pygame.draw.circle(screen, LARGE_FOOD_BORDER, center, CELL_SIZE // 2 - 5, 4)
    pygame.draw.line(screen, WHITE, (center[0] - 8, center[1]), (center[0] + 8, center[1]), 3)
    pygame.draw.line(screen, WHITE, (center[0], center[1] - 8), (center[0], center[1] + 8), 3)


def draw_obstacles(obstacles):
    for x, y in obstacles:
        pygame.draw.rect(screen, GRAY, (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))
        pygame.draw.rect(screen, BLACK, (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE), 1)


def draw_level_banner(stage):
    banner_color = (255, 230, 140)
    banner_rect = pygame.Rect(0, HEIGHT - 60, WIDTH, 60)
    pygame.draw.rect(screen, banner_color, banner_rect)
    pygame.draw.line(screen, BLACK, (0, HEIGHT - 60), (WIDTH, HEIGHT - 60), 2)
    draw_text(f"Stage {stage}: {LEVEL_NAMES[stage - 1]}", small_font, BLACK, screen, WIDTH // 2, HEIGHT - 30)


def draw_button(text, rect, hover=False):
    base = pygame.Color(255, 180, 0) if hover else pygame.Color(220, 140, 0)
    color = base.lerp(pygame.Color(255, 220, 120), 0.12) if hover else base
    pygame.draw.rect(screen, color, rect, border_radius=16)
    pygame.draw.rect(screen, BLACK, rect, 2, border_radius=16)
    draw_text(text, small_font, BLACK, screen, rect.centerx, rect.centery)


def draw_color_option(color, rect, label, selected=False):
    pygame.draw.rect(screen, (25, 25, 40), rect.inflate(8, 8), border_radius=16)
    pygame.draw.rect(screen, color, rect, border_radius=14)
    border_color = YELLOW if selected else WHITE
    pygame.draw.rect(screen, border_color, rect, 3 if selected else 2, border_radius=14)
    label_text = font.render(label, True, WHITE)
    label_rect = label_text.get_rect(center=(rect.centerx, rect.bottom + 18))
    screen.blit(label_text, label_rect)


def show_settings_screen(current_index):
    dialog = pygame.Rect(60, 80, WIDTH - 120, HEIGHT - 160)
    back_rect = pygame.Rect(WIDTH // 2 - 90, HEIGHT - 100, 180, 50)
    option_rects = []
    for i in range(len(SNAKE_COLOR_OPTIONS)):
        option_rects.append(pygame.Rect(110 + i * 104, HEIGHT // 2 - 40, 78, 78))

    while True:
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()[0]

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return current_index
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back_rect.collidepoint(mouse_pos):
                    return current_index
                for idx, rect in enumerate(option_rects):
                    if rect.collidepoint(mouse_pos):
                        current_index = idx

        draw_menu_background()
        draw_panel(dialog)
        draw_text("Settings", font, YELLOW, screen, WIDTH // 2, 130)
        draw_text("Choose your snake color", small_font, WHITE, screen, WIDTH // 2, 170)
        draw_text("Current color preview", small_font, WHITE, screen, WIDTH // 2, HEIGHT // 2 - 90)

        color_preview = pygame.Rect(WIDTH // 2 - 55, HEIGHT // 2 - 60, 110, 110)
        pygame.draw.rect(screen, SNAKE_COLOR_OPTIONS[current_index][0], color_preview, border_radius=22)
        pygame.draw.rect(screen, WHITE, color_preview, 3, border_radius=22)

        for idx, ((color, label), rect) in enumerate(zip(SNAKE_COLOR_OPTIONS, option_rects)):
            draw_color_option(color, rect, label, selected=(idx == current_index))

        is_hover_back = back_rect.collidepoint(mouse_pos)
        draw_button("Back", back_rect, hover=is_hover_back)
        pygame.display.flip()
        clock.tick(30)


def show_start_screen():
    start_rect = pygame.Rect(WIDTH // 2 - 120, HEIGHT // 2 + 20, 240, 60)
    settings_rect = pygame.Rect(WIDTH // 2 - 120, HEIGHT // 2 + 100, 240, 60)
    quit_rect = pygame.Rect(WIDTH // 2 - 120, HEIGHT // 2 + 180, 240, 60)
    global snake_color_index
    while True:
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()[0]

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if start_rect.collidepoint(mouse_pos):
                    return
                if settings_rect.collidepoint(mouse_pos):
                    snake_color_index = show_settings_screen(snake_color_index)
                if quit_rect.collidepoint(mouse_pos):
                    pygame.quit()
                    sys.exit()

        draw_menu_background()
        draw_panel(pygame.Rect(70, 60, WIDTH - 140, HEIGHT - 120))
        draw_text("Snake Adventure", font, YELLOW, screen, WIDTH // 2, 130)
        draw_text("A modern snake game with stages and custom colors", small_font, WHITE, screen, WIDTH // 2, 170)
        draw_text(f"Snake color: {SNAKE_COLOR_OPTIONS[snake_color_index][1]}", small_font, WHITE, screen, WIDTH // 2, HEIGHT // 2 - 30)

        draw_button("Start", start_rect, hover=start_rect.collidepoint(mouse_pos))
        draw_button("Settings", settings_rect, hover=settings_rect.collidepoint(mouse_pos))
        draw_button("Quit", quit_rect, hover=quit_rect.collidepoint(mouse_pos))

        pygame.display.flip()
        clock.tick(30)


def show_game_over(score, stage):
    screen.fill(BLACK)
    draw_text("Game Over", font, YELLOW, screen, WIDTH // 2, HEIGHT // 2 - 40)
    draw_text(f"Score: {score}", small_font, WHITE, screen, WIDTH // 2, HEIGHT // 2 + 10)
    draw_text("Press R to restart or Q to quit", small_font, WHITE, screen, WIDTH // 2, HEIGHT // 2 + 50)
    draw_text(f"Final Stage: {stage}", small_font, WHITE, screen, WIDTH // 2, HEIGHT // 2 + 90)
    pygame.display.flip()


def get_stage(score):
    current_stage = 1
    for idx, threshold in enumerate(LEVEL_THRESHOLDS):
        if score >= threshold:
            current_stage = idx + 1
    return min(current_stage, len(LEVEL_THRESHOLDS))


def generate_obstacles(snake, food, stage):
    obstacle_count = max(0, min(16, (stage - 1) * 3))
    exclude = set(snake + [food])
    obstacles = []
    while len(obstacles) < obstacle_count:
        position = random_position(exclude.union(obstacles))
        obstacles.append(position)
    return obstacles


def main():
    show_start_screen()

    eat_sound = create_eat_sound()
    lose_sound = create_lose_sound()
    snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
    direction = (1, 0)
    food = random_position(snake)
    large_food = None
    score = 0
    stage = 1
    speed = 5
    game_over = False
    obstacles = []
    level_banner_timer = 0
    normal_food_eaten = 0
    pending_growth = 0
    lose_sound_played = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and direction != (0, 1):
                    direction = (0, -1)
                elif event.key == pygame.K_DOWN and direction != (0, -1):
                    direction = (0, 1)
                elif event.key == pygame.K_LEFT and direction != (1, 0):
                    direction = (-1, 0)
                elif event.key == pygame.K_RIGHT and direction != (-1, 0):
                    direction = (1, 0)
                elif event.key == pygame.K_r and game_over:
                    return main()
                elif event.key == pygame.K_q and game_over:
                    pygame.quit()
                    sys.exit()

        if not game_over:
            head_x, head_y = snake[0]
            new_head = (head_x + direction[0], head_y + direction[1])

            if (
                new_head[0] < 0
                or new_head[0] >= GRID_WIDTH
                or new_head[1] < 0
                or new_head[1] >= GRID_HEIGHT
                or new_head in snake
                or new_head in obstacles
            ):
                game_over = True
                if lose_sound and not lose_sound_played:
                    lose_sound.play()
                    lose_sound_played = True

            snake.insert(0, new_head)

            if new_head == food:
                score += 1
                normal_food_eaten += 1
                pending_growth += 1
                if eat_sound:
                    eat_sound.play()
                food = random_position(snake + obstacles + ([large_food] if large_food else []))
                if normal_food_eaten >= 6 and large_food is None:
                    large_food = random_position(snake + obstacles + [food])
                    normal_food_eaten = 0
                new_stage = get_stage(score)
                if new_stage != stage:
                    stage = new_stage
                    speed = min(18, 5 + stage * 2)
                    obstacles = generate_obstacles(snake, food, stage)
                    level_banner_timer = 60
            elif large_food and new_head == large_food:
                score += 3
                pending_growth += 3
                if eat_sound:
                    eat_sound.play()
                large_food = None
                new_stage = get_stage(score)
                if new_stage != stage:
                    stage = new_stage
                    speed = min(18, 5 + stage * 2)
                    obstacles = generate_obstacles(snake, food, stage)
                    level_banner_timer = 60
            elif pending_growth > 0:
                pending_growth -= 1
            else:
                snake.pop()

        screen.fill(STAGE_COLORS[stage - 1])
        draw_grid()
        draw_obstacles(obstacles)
        draw_food(food)
        if large_food:
            draw_large_food(large_food)
        draw_snake(snake, direction, SNAKE_COLOR_OPTIONS[snake_color_index][0])
        draw_text(f"Score: {score}", small_font, WHITE, screen, 90, 20)
        draw_text(f"Stage: {stage}", small_font, WHITE, screen, WIDTH - 80, 20)
        draw_text(f"Next: {LEVEL_THRESHOLDS[min(stage, len(LEVEL_THRESHOLDS) - 1)]}", small_font, WHITE, screen, WIDTH - 260, 20)

        if level_banner_timer > 0:
            draw_level_banner(stage)
            level_banner_timer -= 1

        if game_over:
            show_game_over(score, stage)
        else:
            pygame.display.flip()
            clock.tick(speed)


if __name__ == "__main__":
    main()
