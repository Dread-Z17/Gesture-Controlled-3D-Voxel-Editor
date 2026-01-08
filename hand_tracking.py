import cv2
import mediapipe as mp
import math
import gesture_events as ge

def start_hand_tracking():
    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils

    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    )

    cap = cv2.VideoCapture(0)

    def distance(p1, p2):
        return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)

    pinching = False

    while True:
        success, frame = cap.read()
        if not success:
            break

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(frame_rgb)

        # reset gesture flags every frame
        ge.pinch_start = False
        ge.pinch_hold = False
        ge.pinch_release = False

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:

                # draw hand
                mp_drawing.draw_landmarks(
                    frame, hand_landmarks, mp_hands.HAND_CONNECTIONS
                )

                thumb_tip = hand_landmarks.landmark[4]
                index_tip = hand_landmarks.landmark[8]

                # calculate pinch distance FIRST
                d = distance(thumb_tip, index_tip)

                # now safely store shared values
                ge.latest_index = (index_tip.x, index_tip.y)
                ge.pinch_distance = d

                if d < 0.05 and not pinching:
                    pinching = True
                    ge.pinch_start = True

                elif d < 0.05 and pinching:
                    ge.pinch_hold = True

                elif d >= 0.05 and pinching:
                    pinching = False
                    ge.pinch_release = True

        cv2.imshow("Hand Tracking", frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()
