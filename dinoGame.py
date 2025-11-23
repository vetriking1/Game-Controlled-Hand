import webbrowser
from math import hypot

import cv2
import mediapipe as mp
import pyautogui


def open_website():
    webbrowser.open("https://chromedino.com/black/")


def dino_game_controller():
    open_website()
    mp_drawing = mp.solutions.drawing_utils
    mp_hands = mp.solutions.hands

    hands = mp_hands.Hands(min_detection_confidence=0.3, min_tracking_confidence=0.3)

    cap = cv2.VideoCapture(1)

    while cap.isOpened():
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
                    pyautogui.press("space")  # Trigger jump in Dino Game
                    cv2.putText(
                        image,
                        "Jump!",
                        (50, 50),
                        cv2.FONT_HERSHEY_PLAIN,
                        3,
                        (255, 0, 0),
                        3,
                    )

                # Draw line between thumb and index finger
                cv2.line(image, (thumb_x, thumb_y), (index_x, index_y), (0, 255, 0), 2)

                # Draw circles at the thumb and index finger points
                cv2.circle(image, (thumb_x, thumb_y), 10, (0, 0, 255), cv2.FILLED)
                cv2.circle(image, (index_x, index_y), 10, (0, 0, 255), cv2.FILLED)

                # Display the distance between thumb and index finger
                cv2.putText(
                    image,
                    f"Distance: {int(distance)}",
                    (thumb_x + 10, thumb_y - 10),
                    cv2.FONT_HERSHEY_PLAIN,
                    2,
                    (255, 255, 0),
                    2,
                )

                # Draw hand landmarks for visualization
                mp_drawing.draw_landmarks(
                    image, hand_landmarks, mp_hands.HAND_CONNECTIONS
                )

        cv2.imshow("Dino Game Controller", image)

        if cv2.waitKey(5) & 0xFF == 27:  # Press 'Esc' to exit
            break

    cap.release()
    cv2.destroyAllWindows()


# Run the controller
dino_game_controller()
