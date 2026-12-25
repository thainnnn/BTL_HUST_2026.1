import cv2
import time
import serial
import numpy as np
from math import * 
from cvzone.HandTrackingModule import HandDetector

cap = cv2.VideoCapture(0)
detector = HandDetector(detectionCon=0.8, maxHands = 1)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 720)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)

open_pump = [1, 1, 0, 0, 0]
close_pump = [1, 0, 0, 0, 0]
rotate_loof = [[0, 1, 1, 1, 1], [1, 1, 1, 1, 1],
               [1, 0, 1, 1, 1], [1, 1, 1, 1, 1]]
is_open = False

# Drawing hand
def drawing_hand(hand, img):
    lmList = hand["lmList"]
    for i in range(21):
        cv2.circle(img, (lmList[i][0], lmList[i][1]), 3, (255, 0, 255), cv2.FILLED)

def roundtofive(n):
    return round(n / 5) * 5

# Pyserial
Srl = serial.Serial('COM3', baudrate=9600)
cmd = ""
Hold_seconds = 0.5
start_time = None
confirmed = False
now_level, last_level = None, None
t1_level, t2_level = None, None
text = "CLOSE"
degree_val = "0"
mode = "AUTO"
isAutoMode = True

Srl.write(b"AUTO\n")

while True:
    success, frame = cap.read()
    if not success:
        break
        
    frame = cv2.flip(frame, 1)
    hands, img = detector.findHands(frame)

    if hands:
        if(isAutoMode == True):
            Srl.write(b"MANUAL\n")
            isAutoMode = False
            mode = "MANUAL"
            print(mode)
        hand = hands[0]
        drawing_hand(hand, frame)
        finger = detector.fingersUp(hand)
        #print(finger)
        if (finger == open_pump and is_open == False):
            is_open = True
            print("OPEN")
            cmd = "OPEN\n"
            text = "OPEN"
            # OPEN
            Srl.write(cmd.encode("utf-8"))
        elif (finger == close_pump and is_open == True):
            is_open = False
            print("CLOSE")
            cmd = "CLOSE\n"
            text = "CLOSE"
            # CLOSE
            Srl.write(cmd.encode("utf-8"))

        elif (finger in rotate_loof):
            lmList = hand["lmList"]
            x1, y1 = lmList[0][0], lmList[0][1]
            x2, y2 = lmList[12][0], lmList[12][1]
            dist_target, _, img = detector.findDistance(lmList[4][0:2], lmList[8][0:2], img)

            dist_ref, _, img = detector.findDistance(lmList[0][0:2], lmList[9][0:2], img)

            # 0 -> 100%
            vmin, vmax = 0.16, 1.5
            ratio = dist_target / dist_ref

            level = float(np.interp(ratio, [vmin, vmax], [0, 180]))
            level = roundtofive(level)
            degree_val = str(level)

            now_level = level
            t1_level = level
            now = time.monotonic()

            if(now_level == last_level and t1_level != t2_level):
                if start_time is None:
                    start_time = now
                    confirmed = False
                if (now - start_time) >= Hold_seconds and not confirmed:
                    t2_level = t1_level
                    confirmed = True
                    print(level, "*")
                    Srl.write(f"{level}\n".encode("utf-8"))

            else:
                start_time = None
                confirmed = False
                last_level = now_level
    else:
        if(isAutoMode == False):
            Srl.write(b"AUTO\n")
            isAutoMode = True
            mode = "AUTO"
            print(mode)

    cv2.putText(
        img = img,
        text = mode,
        org = (30, 30),
        fontFace=cv2.FONT_HERSHEY_COMPLEX,
        fontScale=1,
        color=(255, 0, 0),
        thickness=2,
        lineType=cv2.LINE_AA,
    )
    cv2.putText(
        img = img,
        text = text,
        org = (30, 60),
        fontFace=cv2.FONT_HERSHEY_COMPLEX,
        fontScale=1,
        color=(255, 0, 0),
        thickness=2,
        lineType=cv2.LINE_AA,
    )
    cv2.putText(
        img = img,
        text = degree_val + "\u00b0",
        org = (30, 90),
        fontFace=cv2.FONT_HERSHEY_COMPLEX,
        fontScale=1,
        color=(255, 0, 0),
        thickness=2,
        lineType=cv2.LINE_AA,
    )




    cv2.imshow("FRAME", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()