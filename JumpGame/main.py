import math
import random
import sys
import threading
from math import hypot

import cv2
import mediapipe as mp
import pygame

# Initialize pygame
pygame.init()

# Screen dimensions (increased height for better visibility)
WIDTH, HEIGHT = 1024, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Endless Runner")

# Scale factors
SCALE = 2.5  # Increase this to make everything bigger

# Font setup
pygame.font.init()
FONT = pygame.font.Font(None, 48)
LARGE_FONT = pygame.font.Font(None, 74)

# Game states
PLAYING = "playing"
GAME_OVER = "game_over"
game_state = PLAYING

# Score
score = 0
high_score = 0

# Gesture Control Variables
should_jump = False
gesture_lock = threading.Lock()


# Load and scale assets
def load_scale_image(path, scale=SCALE):
    img = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(
        img, (img.get_width() * scale, img.get_height() * scale)
    )


# Load scaled assets
sprite_sheet = load_scale_image("./asset/Run (32x32).png")
grass_tile = load_scale_image("./asset/grass2.png")
bat_spriteSheet = load_scale_image("./asset/bat.png")
spike_head_img = load_scale_image("./asset/spikeHead.png")
bird_spriteSheet = load_scale_image("./asset/bird.png")
pig_spriteSheet = load_scale_image("./asset/pig.png")
chicken_spriteSheet = load_scale_image("./asset/chiken.png")
rino_spritSheet = load_scale_image("./asset/rinno.png")

# Constants
FRAME_WIDTH, FRAME_HEIGHT = int(32 * SCALE), int(32 * SCALE)
RUNNING_FRAMES = 12
FPS = 60
TILE_WIDTH, TILE_HEIGHT = int(32 * SCALE), int(32 * SCALE)
GRAVITY = 1.5
SCROLL_SPEED = 8
ENEMY_SPEED = 8
JUMP_VELOCITY = -25

# Extract running frames from scaled sprite sheet
running_frames = [
    sprite_sheet.subsurface(pygame.Rect(i * FRAME_WIDTH, 0, FRAME_WIDTH, FRAME_HEIGHT))
    for i in range(RUNNING_FRAMES)
]

# Extract enemy animation frames
bat_frames = [
    bat_spriteSheet.subsurface(
        pygame.Rect(
            i * bat_spriteSheet.get_width() / 7,
            0,
            bat_spriteSheet.get_width() / 7,
            bat_spriteSheet.get_height(),
        )
    )
    for i in range(7)
]

pig_frames = [
    pig_spriteSheet.subsurface(
        pygame.Rect(
            i * pig_spriteSheet.get_width() / 12,
            0,
            pig_spriteSheet.get_width() / 12,
            pig_spriteSheet.get_height(),
        )
    )
    for i in range(12)
]

chicken_frames = [
    chicken_spriteSheet.subsurface(
        pygame.Rect(
            i * chicken_spriteSheet.get_width() / 14,
            0,
            chicken_spriteSheet.get_width() / 14,
            chicken_spriteSheet.get_height(),
        )
    )
    for i in range(14)
]

rino_frames = [
    rino_spritSheet.subsurface(
        pygame.Rect(
            i * rino_spritSheet.get_width() / 6,
            0,
            rino_spritSheet.get_width() / 6,
            rino_spritSheet.get_height(),
        )
    )
    for i in range(6)
]

bird_frames = [
    bird_spriteSheet.subsurface(
        pygame.Rect(
            i * bird_spriteSheet.get_width() / 9,
            0,
            bird_spriteSheet.get_width() / 9,
            bird_spriteSheet.get_height(),
        )
    )
    for i in range(9)
]

# Load jump and landing images
jump_image = load_scale_image("./asset/Jump (32x32).png")
landing_image = load_scale_image("./asset/Fall (32x32).png")

# Player setup
player = pygame.Rect(
    100, HEIGHT - TILE_HEIGHT - FRAME_HEIGHT, FRAME_WIDTH, FRAME_HEIGHT
)
player_velocity = 0
is_jumping = False

# Animation variables
current_frame = 0
frame_delay = 5
frame_counter = 0

# Grass scrolling setup
grass_offset = 0

# Enemy setup
enemies = []
enemy_spawn_delay = 80
enemy_spawn_counter = 0


def gesture_control_thread():
    global should_jump

    mp_drawing = mp.solutions.drawing_utils
    mp_hands = mp.solutions.hands

    hands = mp_hands.Hands(min_detection_confidence=0.3, min_tracking_confidence=0.3)

    cap = cv2.VideoCapture(1)

    while True:
        success, image = cap.read()

        if not success:
            print("Ignoring empty camera frame.")
            continue

        image = cv2.flip(image, 1)
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = hands.process(image_rgb)

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                h, w, c = image.shape
                thumb_x = thumb_y = index_x = index_y = 0

                for id_data, location in enumerate(hand_landmarks.landmark):
                    if id_data == 4:  # Thumb tip
                        thumb_x, thumb_y = int(location.x * w), int(location.y * h)
                    elif id_data == 8:  # Index finger tip
                        index_x, index_y = int(location.x * w), int(location.y * h)

                # Calculate the distance
                distance = hypot(index_x - thumb_x, index_y - thumb_y)

                # Check if pinch gesture (distance < threshold) to jump
                if distance < 30:
                    with gesture_lock:
                        should_jump = True
                    cv2.putText(
                        image,
                        "Jump!",
                        (50, 50),
                        cv2.FONT_HERSHEY_PLAIN,
                        3,
                        (0, 255, 0),
                        3,
                    )

                # Draw visualization
                cv2.line(image, (thumb_x, thumb_y), (index_x, index_y), (0, 255, 0), 2)
                cv2.circle(image, (thumb_x, thumb_y), 10, (0, 0, 255), cv2.FILLED)
                cv2.circle(image, (index_x, index_y), 10, (0, 0, 255), cv2.FILLED)
                cv2.putText(
                    image,
                    f"Distance: {int(distance)}",
                    (thumb_x + 10, thumb_y - 10),
                    cv2.FONT_HERSHEY_PLAIN,
                    2,
                    (255, 255, 255),
                    2,
                )

                mp_drawing.draw_landmarks(
                    image, hand_landmarks, mp_hands.HAND_CONNECTIONS
                )

        cv2.imshow("Game Controller", image)

        if cv2.waitKey(5) & 0xFF == 27:  # Press 'Esc' to exit
            break

    cap.release()
    cv2.destroyAllWindows()


# Start gesture control in a separate thread
gesture_thread = threading.Thread(target=gesture_control_thread, daemon=True)
gesture_thread.start()


class Enemy:
    def __init__(self, x, y, enemy_type, frames):
        self.rect = pygame.Rect(x, y, FRAME_WIDTH, FRAME_HEIGHT)
        self.type = enemy_type
        self.frames = frames
        self.current_frame = 0
        self.frame_counter = 0
        self.frame_delay = 5
        self.initial_y = y
        self.time = 0
        self.collision_rect = self.rect.inflate(-20, -20)

    def update(self):
        self.rect.x -= ENEMY_SPEED
        self.collision_rect.x = self.rect.x + 10

        self.frame_counter += 1
        if self.frame_counter >= self.frame_delay:
            self.frame_counter = 0
            self.current_frame = (self.current_frame + 1) % len(self.frames)

        if self.type in ["bat", "bird"]:
            self.time += 0.05
            self.rect.y = self.initial_y + math.sin(self.time) * (70 * SCALE)
            self.collision_rect.y = self.rect.y + 10

    def draw(self, screen):
        screen.blit(self.frames[self.current_frame], self.rect)


def spawn_enemy():
    ground_enemies = [
        ("pig", pig_frames),
        ("chicken", chicken_frames),
        ("rino", rino_frames),
    ]

    flying_enemies = [
        ("bat", bat_frames),
        ("bird", bird_frames),
        ("spike_head", [spike_head_img]),
    ]

    if random.random() < 0.5:
        enemy_type, frames = random.choice(ground_enemies)
        y = HEIGHT - TILE_HEIGHT - FRAME_HEIGHT
    else:
        enemy_type, frames = random.choice(flying_enemies)
        min_height = HEIGHT // 4
        max_height = HEIGHT - (TILE_HEIGHT + FRAME_HEIGHT) * 2
        y = random.randint(min_height, max_height)

    new_enemy = Enemy(WIDTH, y, enemy_type, frames)
    enemies.append(new_enemy)


def update_enemies():
    global enemy_spawn_counter, score

    if game_state == PLAYING:
        enemy_spawn_counter += 1
        if enemy_spawn_counter >= enemy_spawn_delay:
            spawn_enemy()
            enemy_spawn_counter = 0

    for enemy in enemies[:]:
        enemy.update()
        enemy.draw(screen)

        if enemy.rect.right < 0:
            enemies.remove(enemy)
            if game_state == PLAYING:
                score += 10


def check_collision():
    player_hitbox = player.inflate(-20, -20)
    for enemy in enemies:
        if player_hitbox.colliderect(enemy.collision_rect):
            return True
    return False


def draw_grass():
    global grass_offset
    if game_state == PLAYING:
        grass_offset -= SCROLL_SPEED
        if grass_offset <= -TILE_WIDTH:
            grass_offset = 0
    for x in range(0, WIDTH + TILE_WIDTH, TILE_WIDTH):
        screen.blit(grass_tile, (x + grass_offset, HEIGHT - TILE_HEIGHT))


def draw_score():
    score_text = FONT.render(f"Score: {score}", True, (0, 0, 0))
    screen.blit(score_text, (20, 20))

    high_score_text = FONT.render(f"High Score: {high_score}", True, (0, 0, 0))
    screen.blit(high_score_text, (20, 70))


def draw_game_over():
    game_over_text = LARGE_FONT.render("GAME OVER", True, (255, 0, 0))
    restart_text = FONT.render("Press SPACE to restart", True, (0, 0, 0))

    screen.blit(
        game_over_text,
        (
            WIDTH // 2 - game_over_text.get_width() // 2,
            HEIGHT // 2 - game_over_text.get_height() // 2,
        ),
    )
    screen.blit(
        restart_text,
        (
            WIDTH // 2 - restart_text.get_width() // 2,
            HEIGHT // 2 + game_over_text.get_height(),
        ),
    )


def reset_game():
    global game_state, score, player_velocity, is_jumping, enemies
    game_state = PLAYING
    player.y = HEIGHT - TILE_HEIGHT - FRAME_HEIGHT
    player_velocity = 0
    is_jumping = False
    enemies.clear()
    score = 0


def check_jump_trigger():
    global should_jump
    with gesture_lock:
        if should_jump:
            should_jump = False
            return True
    return False


# Clock
clock = pygame.time.Clock()

# Game loop
running = True
while running:
    screen.fill((135, 206, 235))  # Sky blue background
    draw_grass()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if game_state == PLAYING and not is_jumping:
                    is_jumping = True
                    player_velocity = JUMP_VELOCITY
                elif game_state == GAME_OVER:
                    reset_game()

    if game_state == PLAYING:
        # Check for gesture-triggered jump
        if check_jump_trigger() and not is_jumping:
            is_jumping = True
            player_velocity = JUMP_VELOCITY

        # Player mechanics
        if is_jumping:
            player_velocity += GRAVITY
            player.y += player_velocity
            if player.y >= HEIGHT - TILE_HEIGHT - FRAME_HEIGHT:
                player.y = HEIGHT - TILE_HEIGHT - FRAME_HEIGHT
                is_jumping = False
                player_velocity = 0

        # Animation
        if is_jumping and player_velocity < 0:
            screen.blit(jump_image, (player.x, player.y))
        elif is_jumping and player_velocity > 0:
            screen.blit(landing_image, (player.x, player.y))
        else:
            frame_counter += 1
            if frame_counter >= frame_delay:
                frame_counter = 0
                current_frame = (current_frame + 1) % len(running_frames)
            screen.blit(running_frames[current_frame], (player.x, player.y))

        if check_collision():
            game_state = GAME_OVER
            if score > high_score:
                high_score = score

    update_enemies()
    draw_score()

    if game_state == GAME_OVER:
        draw_game_over()

    pygame.display.flip()
    clock.tick(FPS)
