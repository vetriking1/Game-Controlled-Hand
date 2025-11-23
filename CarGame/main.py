import random
import sys

import cv2
import mediapipe as mp
import pygame

# Initialize MediaPipe
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.4,
    min_tracking_confidence=0.4,
)


def get_hand_position(landmarks, SCREEN_WIDTH, frame_height):
    """Calculate average hand position from all landmarks"""
    if not landmarks:
        return None

    x_coords = []
    y_coords = []
    for lm in landmarks.landmark:
        x_coords.append(lm.x)
        y_coords.append(lm.y)

    avg_x = sum(x_coords) / len(x_coords)
    avg_y = sum(y_coords) / len(y_coords)

    return (int(avg_x * SCREEN_WIDTH), int(avg_y * frame_height))


# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 800

# Setup display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Car Game")

# Load and scale images
main_car = pygame.image.load("./assets/main_car.png")
red_car = pygame.image.load("./assets/car_red.png")
police_car = pygame.image.load("./assets/police_car.png")
red_tank = pygame.image.load("./assets/red_tank.png")
orange_car = pygame.image.load("./assets/orange_car.png")
green_car = pygame.image.load("./assets/car_green.png")


# Resize cars
car_images = [
    pygame.transform.scale(red_car, (100, 100)),
    pygame.transform.scale(police_car, (100, 100)),
    pygame.transform.scale(red_tank, (100, 100)),
    pygame.transform.scale(orange_car, (100, 100)),
    pygame.transform.scale(green_car, (100, 100)),
]
main_car = pygame.transform.scale(main_car, (100, 100))

# Road image
road = pygame.image.load("./assets/road.png")
road = pygame.transform.scale(road, (SCREEN_WIDTH, road.get_height()))
road_height = road.get_height()

# Game variables
car_x = SCREEN_WIDTH // 2 - 50
car_y = SCREEN_HEIGHT - 150
scroll_speed = 9
offset_y = 0
enemy_cars = []
enemy_speed = 10
spawn_timer = 0
SPAWN_INTERVAL = 43
score = 0
game_over = False

# Font setup
font = pygame.font.SysFont("Arial", 36)

flag_left = False
flag_right = False


def spawn_enemy_car():
    x_positions = [
        SCREEN_WIDTH // 4 - 50,
        SCREEN_WIDTH // 2 - 50,
        3 * SCREEN_WIDTH // 4 - 50,
    ]
    enemy_x = random.choice(x_positions)
    enemy_y = -100
    car_image = random.choice(car_images)
    enemy_cars.append({"x": enemy_x, "y": enemy_y, "image": car_image})


def check_collision(main_car_rect, enemy_rect):
    return main_car_rect.colliderect(enemy_rect)


def display_game_over():
    game_over_text = font.render("GAME OVER", True, (255, 0, 0))
    final_score = font.render(f"Final Score: {score}", True, (255, 255, 255))
    score_file = open("score.txt", "r+")

    high_score = int(score_file.read())
    if score > high_score:
        score_file.seek(0)
        score_file.truncate()
        score_file.write(str(score))
        high_score = score
    high_score_text = font.render(f"High Score: {high_score}", True, (255, 255, 255))
    restart_text = font.render("Press SPACE to restart", True, (255, 255, 0))

    screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 50))
    screen.blit(final_score, (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 10))
    screen.blit(high_score_text, (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 40))
    screen.blit(restart_text, (SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 + 80))


# Camera setup
cap = cv2.VideoCapture(1)
# Set camera resolution to a small size
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 160)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 120)

# Game loop
clock = pygame.time.Clock()

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    # Process camera frame
    flipped_image = cv2.flip(frame, 1)
    frame_rgb = cv2.cvtColor(flipped_image, cv2.COLOR_BGR2RGB)
    results = hands.process(frame_rgb)

    # Draw hand landmarks on camera feed
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(
                flipped_image, hand_landmarks, mp_hands.HAND_CONNECTIONS
            )

            # Control car with hand position
            hand_pos = get_hand_position(hand_landmarks, SCREEN_WIDTH, SCREEN_HEIGHT)
            if hand_pos and not game_over:
                center_x = SCREEN_WIDTH / 2
                if hand_pos[0] < center_x - 50:
                    car_x = max(0, car_x - 13)
                elif hand_pos[0] > center_x + 50:
                    car_x = min(SCREEN_WIDTH - 100, car_x + 13)

    # Draw game elements
    screen.fill((0, 0, 0))

    # Scroll the road
    offset_y -= scroll_speed
    if offset_y <= -road_height:
        offset_y = 0

    # Draw repeated road tiles
    for i in range(-1, SCREEN_HEIGHT // road_height + 2):
        screen.blit(road, (0, i * road_height - offset_y))

    # Draw main car
    screen.blit(main_car, (car_x, car_y))
    main_car_rect = pygame.Rect(car_x, car_y, 100, 100)

    # Handle enemy cars
    if not game_over:
        spawn_timer += 1
        if spawn_timer >= SPAWN_INTERVAL:
            spawn_enemy_car()
            spawn_timer = 0
        score += 1

    # Move and draw enemy cars
    for enemy_car in enemy_cars[:]:
        enemy_car["y"] += enemy_speed
        screen.blit(enemy_car["image"], (enemy_car["x"], enemy_car["y"]))

        # Check collisions
        enemy_rect = pygame.Rect(enemy_car["x"], enemy_car["y"], 100, 100)
        if check_collision(main_car_rect, enemy_rect):
            game_over = True

    # Remove off-screen cars
    enemy_cars = [car for car in enemy_cars if car["y"] < SCREEN_HEIGHT]

    # Draw score
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (10, 10))

    # Convert and draw camera feed in top-right corner
    camera_surface = pygame.surfarray.make_surface(
        cv2.cvtColor(flipped_image, cv2.COLOR_BGR2RGB).swapaxes(0, 1)
    )
    screen.blit(
        camera_surface, (SCREEN_WIDTH - 160, 0)
    )  # Draw camera in top-right corner

    # Handle game over
    if game_over:
        display_game_over()

    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            cap.release()
            pygame.quit()
            sys.exit()

        # Keyboard controls
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                flag_left = True
            if event.key == pygame.K_RIGHT:
                flag_right = True
            if event.key == pygame.K_SPACE and game_over:
                # Reset game
                game_over = False
                car_x = SCREEN_WIDTH // 2 - 50
                enemy_cars.clear()
                score = 0
                spawn_timer = 0

        # Check for key release
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_LEFT:
                flag_left = False
            if event.key == pygame.K_RIGHT:
                flag_right = False

    # Update main_car position based on flags
    if flag_left and car_x > 0 and not game_over:
        car_x -= 10
    if flag_right and car_x < SCREEN_WIDTH - 100 and not game_over:
        car_x += 10

    pygame.display.update()
    clock.tick(60)

# Cleanup
cap.release()
pygame.quit()
sys.exit()
