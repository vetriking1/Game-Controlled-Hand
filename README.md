# Gesture-Controlled Python Games

[![Python Version](https://img.shields.io/badge/python-3.x-blue.svg)](https://python.org)
[![pygame](https://img.shields.io/badge/pygame-2.1.2-green.svg)](https://www.pygame.org/)
[![opencv](https://img.shields.io/badge/opencv-4.5.5-blue.svg)](https://opencv.org/)
[![mediapipe](https://img.shields.io/badge/mediapipe-0.8.9-red.svg)](https://google.github.io/mediapipe/)

This repository contains a collection of simple yet engaging games developed in Python. What makes them unique is that they are controlled using hand gestures via your webcam, powered by OpenCV and MediaPipe!

## Games Included

| Game | Description |
|---|---|
| **Dino Game** | A fun take on the classic Chrome dinosaur game. Make a "pinch" gesture to make the dino jump over obstacles. |
| **Car Game** | A fast-paced car racing game. Move your hand left and right to dodge other cars on the road. |
| **Jump Game** | A vibrant endless runner. Make a "pinch" gesture to jump over various enemies and obstacles. |

## Getting Started

Follow these instructions to get the games up and running on your local machine.

### Prerequisites

You need to have Python installed on your system. You will also need a webcam to play the games.

### Installation

1.  Clone the repository to your local machine:
    ```bash
    git clone https://github.com/your-username/your-repository-name.git
    ```
2.  Navigate to the project directory:
    ```bash
    cd Games
    ```
3.  Install the required dependencies using the `requirements.txt` file:
    ```bash
    pip install -r requirements.txt
    ```

## How to Run a Game

You can run each game by executing its main Python file.

### Dino Game

```bash
python dinoGame.py
```

### Car Game

```bash
cd CarGame
python main.py
```

### Jump Game

```bash
cd JumpGame
python main.py
```

## Controls

The games are controlled using hand gestures captured through your webcam.

-   **Car Game:** Move your hand horizontally across the camera's view to steer the car left or right.
-   **Dino Game & Jump Game:** Use a "pinch" gesture (bringing your thumb and index finger together) to make the character jump.

## Dependencies

This project relies on the following Python libraries:

-   `pygame`: For creating the game window and handling graphics and sound.
-   `opencv-python`: For accessing the webcam and capturing video feed.
-   `mediapipe`: For hand tracking and gesture recognition.
-   `pyautogui`: For programmatically controlling the mouse and keyboard (used in the Dino Game).

All dependencies are listed in the `requirements.txt` file.
