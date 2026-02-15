import pygame
import random
import sys
import math
import array

pygame.init()
pygame.mixer.init(frequency=44100, size=-16, channels=1)

# ===================== SCREEN =====================
WIDTH, HEIGHT = 480, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Endless Funny Car Dodge")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 26)
big_font = pygame.font.SysFont("Arial", 60)

# ===================== COLORS =====================
WHITE = (255, 255, 255)
GRAY = (60, 60, 60)
DARK_GRAY = (25, 25, 25)
YELLOW = (255, 200, 0)
RED = (200, 40, 40)
BLUE = (40, 140, 255)
BLACK = (0, 0, 0)
GREEN = (60, 200, 120)
TREE_GREEN = (20, 130, 40)
TREE_BROWN = (100, 60, 20)

# ===================== PLAYER =====================
car_width = 50
car_height = 90
player_lane = 1

lanes = [
    WIDTH//4 - car_width//2,
    WIDTH//2 - car_width//2,
    3*WIDTH//4 - car_width//2
]

# ===================== GAME STATE =====================
obstacles = []
score = 0
high_score = 0
game_over = False
crash_message = ""

funny_messages = [
    "You parked on another car 😂",
    "Driving license revoked 🚓",
    "Insurance premium increased 💸",
    "That was NOT a shortcut 🤦",
    "Speed was fine... brakes were not 😭"
]

# ===================== SPEED =====================
base_speed = 6.0
scroll_speed = base_speed   # start at 6
max_speed = 22.0

spawn_delay = 1200
min_spawn_delay = 350
last_spawn = pygame.time.get_ticks()

level = 1
turbo_energy = 100
turbo_active = False

# ===================== PEACEFUL ENGINE SOUND =====================
sample_rate = 44100
duration = 2.0
samples = int(sample_rate * duration)
buffer = array.array("h")
base_freq = 85

for i in range(samples):
    t = i / sample_rate
    wave = math.sin(2 * math.pi * base_freq * t)
    buffer.append(int(wave * 1500))

engine_sound = pygame.mixer.Sound(buffer=buffer)
engine_channel = pygame.mixer.Channel(0)
engine_channel.set_volume(0.2)
engine_channel.play(engine_sound, loops=-1)

# ===================== DRAW ROAD =====================
def draw_road(offset):
    pygame.draw.rect(screen, DARK_GRAY, (0, 0, WIDTH, HEIGHT))
    for i in range(-40, HEIGHT, 40):
        pygame.draw.rect(screen, WHITE, (WIDTH//3 - 5, i + offset, 10, 20))
        pygame.draw.rect(screen, WHITE, (2*WIDTH//3 - 5, i + offset, 10, 20))

# ===================== DRAW CAR =====================
def draw_car(x, y, color):
    pygame.draw.rect(screen, color, (x, y, car_width, car_height), border_radius=10)
    pygame.draw.rect(screen, BLACK, (x+6, y+18, car_width-12, 45), border_radius=6)

# ===================== SIDE TREES =====================
def draw_side_trees(offset):
    spacing = 140
    for y in range(-spacing, HEIGHT + spacing, spacing):
        tree_y = (y + offset) % (HEIGHT + spacing) - spacing

        x_left = 20
        pygame.draw.rect(screen, TREE_BROWN, (x_left + 10, tree_y + 40, 8, 25))
        pygame.draw.circle(screen, TREE_GREEN, (x_left + 15, tree_y + 30), 25)

        x_right = WIDTH - 50
        pygame.draw.rect(screen, TREE_BROWN, (x_right + 10, tree_y + 40, 8, 25))
        pygame.draw.circle(screen, TREE_GREEN, (x_right + 15, tree_y + 30), 25)

# ===================== OBSTACLES =====================
def spawn_obstacles():
    count = random.randint(1, 2)
    lanes_idx = list(range(3))
    random.shuffle(lanes_idx)

    for i in range(count):
        lane = lanes_idx[i]
        obstacles.append(
            pygame.Rect(lanes[lane], -car_height, car_width, car_height)
        )

# ===================== RESET =====================
def reset_game():
    global obstacles, score, game_over, scroll_speed, level, turbo_energy, crash_message
    obstacles = []
    score = 0
    level = 1
    scroll_speed = base_speed
    turbo_energy = 100
    crash_message = ""
    game_over = False
    engine_channel.play(engine_sound, loops=-1)

# ===================== MAIN LOOP =====================
road_offset = 0
tree_offset = 0
running = True

while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if not game_over and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT and player_lane > 0:
                player_lane -= 1
            if event.key == pygame.K_RIGHT and player_lane < 2:
                player_lane += 1

        if game_over and event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_r, pygame.K_SPACE):
                reset_game()

    keys = pygame.key.get_pressed()
    turbo_active = keys[pygame.K_SPACE] and turbo_energy > 0

    if not game_over:
        score += 1
        # ===================== FASTER LEVEL INCREASE =====================
        level = score // 400 + 1  # used to be 800, now 400

        if score == 1:
            normal_speed = base_speed
        else:
            normal_speed = base_speed + (level - 1) * 1.0

        scroll_speed = normal_speed

        if turbo_active:
            scroll_speed += 5
            turbo_energy -= 1.2
        else:
            turbo_energy = min(100, turbo_energy + 0.5)

        scroll_speed = min(scroll_speed, max_speed)
        spawn_delay = max(min_spawn_delay, 1200 - level * 150)

        volume = 0.15 + (scroll_speed / max_speed) * 0.25
        engine_channel.set_volume(min(volume, 0.4))

        road_offset = (road_offset + scroll_speed) % 40
        tree_offset = (tree_offset + scroll_speed) % HEIGHT

        if pygame.time.get_ticks() - last_spawn > spawn_delay:
            spawn_obstacles()
            last_spawn = pygame.time.get_ticks()

        for obs in obstacles:
            obs.y += scroll_speed

        obstacles = [o for o in obstacles if o.y < HEIGHT]

        player_rect = pygame.Rect(lanes[player_lane], HEIGHT-140, car_width, car_height)
        for obs in obstacles:
            if player_rect.colliderect(obs):
                game_over = True
                high_score = max(high_score, score)
                crash_message = random.choice(funny_messages)
                engine_channel.stop()

    # ================= DRAW =================
    screen.fill(GRAY)
    draw_road(road_offset)
    draw_side_trees(tree_offset)

    draw_car(lanes[player_lane], HEIGHT-140, BLUE)

    for obs in obstacles:
        draw_car(obs.x, obs.y, RED)

    screen.blit(font.render(f"Score: {score}", True, YELLOW), (20, 20))
    screen.blit(font.render(f"High: {high_score}", True, WHITE), (20, 50))

    # DISPLAY LEVEL BASED ON NORMAL SPEED ONLY (ignores turbo)
    if normal_speed >= 12:
        display_level = 3
    elif normal_speed >= 8:
        display_level = 2
    else:
        display_level = 1

    screen.blit(font.render(f"Level: {display_level}", True, GREEN), (20, 80))
    # ======== DISPLAY SPEED AS KM/H (x10) ========
    screen.blit(font.render(f"Speed: {int(scroll_speed*10)} km/h", True, WHITE), (20, 110))

    if game_over:
        boom_text = big_font.render("BOOM!", True, RED)
        boom_rect = boom_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 120))
        screen.blit(boom_text, boom_rect)

        message_text = font.render(crash_message, True, WHITE)
        message_rect = message_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 40))
        screen.blit(message_text, message_rect)

        score_text = font.render(f"Final Score: {score}", True, YELLOW)
        score_rect = score_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 10))
        screen.blit(score_text, score_rect)

        restart_text = font.render("Press R or SPACE to try again 😎", True, GREEN)
        restart_rect = restart_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 60))
        screen.blit(restart_text, restart_rect)

    pygame.display.flip()

pygame.quit()
sys.exit()
