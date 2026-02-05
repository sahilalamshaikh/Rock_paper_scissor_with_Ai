import cv2
import cvzone
from cvzone.HandTrackingModule import HandDetector
import time
import random
import pygame

# ---------------- BACKGROUND MUSIC ----------------
pygame.mixer.init()
pygame.mixer.music.load("Resources/bg_music.mp3")
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

# ---------------- CAMERA ----------------
cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)

detector = HandDetector(maxHands=1)

# ---------------- GAME VARIABLES ----------------
timer = 0
stateResult = False
startGame = False
score = [0, 0]  # [AI, Player]
imgAi = None
winnerText = ""

AI_FRAME_POS = (149, 310)
AI_FRAME_SIZE = (250, 250)


# ---------------- PNG CLEAN FUNCTION ----------------
def crop_transparent(img):
    if img.shape[2] == 4:
        alpha = img[:, :, 3]
        coords = cv2.findNonZero(alpha)
        if coords is not None:
            x, y, w, h = cv2.boundingRect(coords)
            img = img[y:y+h, x:x+w]
    return img


def prepare_ai_png(path, size=(250, 250)):
    img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    img = crop_transparent(img)
    img = cv2.resize(img, size, interpolation=cv2.INTER_LANCZOS4)
    return img


# ---------------- GAME LOOP ----------------
while True:
    imgBG = cv2.imread("Resources/BG.png")
    success, img = cap.read()
    imgScaled = cv2.resize(img, (0, 0), None, 0.575, 0.575)
    imgScaled = imgScaled[:, 80:480]

    hands, imgScaled = detector.findHands(imgScaled)

    if startGame:

        if not stateResult:
            timer = time.time() - initialTime
            cv2.putText(imgBG, str(int(timer)), (605, 435),
                        cv2.FONT_HERSHEY_PLAIN, 6, (255, 0, 255), 4)

            if timer > 3:
                stateResult = True
                playerMove = None

                # ----------- PLAYER MOVE DETECTION -----------
                if hands:
                    fingers = detector.fingersUp(hands[0])

                    if fingers == [0, 0, 0, 0, 0]:
                        playerMove = 1  # Rock
                    elif fingers == [1, 1, 1, 1, 1]:
                        playerMove = 2  # Paper
                    elif fingers == [0, 1, 1, 0, 0]:
                        playerMove = 3  # Scissors

                # ----------- AI MOVE -----------
                randomNumber = random.randint(1, 3)
                imgAi = prepare_ai_png(f"Resources/{randomNumber}.png", AI_FRAME_SIZE)

                # ----------- WINNER LOGIC -----------
                if playerMove is None:
                    winnerText = "NO HAND DETECTED"

                elif playerMove == randomNumber:
                    winnerText = "DRAW!"

                elif (playerMove - randomNumber) % 3 == 1:
                    score[1] += 1
                    winnerText = "HURRAY! YOU WON!"

                else:
                    score[0] += 1
                    winnerText = "OOPS! AI WON!"

                resultTime = time.time()

    # Camera feed on BG
    imgScaled = cv2.resize(imgScaled, (400, 420))
    imgBG[234:654, 795:1195] = imgScaled

    # AI move overlay
    if stateResult and imgAi is not None:
        imgBG = cvzone.overlayPNG(imgBG, imgAi, AI_FRAME_POS)

    # Scores
    cv2.putText(imgBG, str(score[0]), (410, 215),
                cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 6)
    cv2.putText(imgBG, str(score[1]), (1112, 215),
                cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 6)

    # Winner text at bottom
    if stateResult:
        cv2.putText(imgBG, winnerText, (420, 690),
                    cv2.FONT_HERSHEY_DUPLEX, 1.5, (0, 255, 255), 4)

        # AUTO RESTART
        if time.time() - resultTime > 3:
            stateResult = False
            startGame = True
            initialTime = time.time()
            winnerText = ""

    cv2.imshow("Rock Paper Scissors AI", imgBG)

    key = cv2.waitKey(1)
    if key == ord('s'):
        startGame = True
        initialTime = time.time()
        stateResult = False
