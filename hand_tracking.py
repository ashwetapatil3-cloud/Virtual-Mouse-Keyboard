"""
Hand Tracking Module
Detects hands and extracts landmark coordinates using MediaPipe.
"""

import cv2
import mediapipe as mp
import math
from typing import List, Tuple, Dict, Any


class HandDetector:
    """
    A hand tracking class using MediaPipe to detect hand landmarks and fingers state.
    """

    def __init__(self, mode: bool = False, max_hands: int = 1, detection_con: float = 0.7, track_con: float = 0.5):
        """
        Initializes the HandDetector with MediaPipe configuration.

        Args:
            mode (bool): Whether to treat the input images as a batch of static and possibly unrelated images, or a video stream.
            max_hands (int): Maximum number of hands to detect.
            detection_con (float): Minimum confidence value ([0.0, 1.0]) for hand detection to be considered successful.
            track_con (float): Minimum confidence value ([0.0, 1.0]) for the hand landmarks to be considered tracked successfully.
        """
        self.mode = mode
        self.max_hands = max_hands
        self.detection_con = detection_con
        self.track_con = track_con

        # Initialize MediaPipe Hands solution
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=self.mode,
            max_num_hands=self.max_hands,
            min_detection_confidence=self.detection_con,
            min_tracking_confidence=self.track_con
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.tip_ids = [4, 8, 12, 16, 20]  # Landmarks for fingertips (Thumb, Index, Middle, Ring, Pinky)
        self.results = None
        self.lm_list = []

    def find_hands(self, img: cv2.Mat, draw: bool = True) -> cv2.Mat:
        """
        Finds hands in a BGR image.

        Args:
            img (cv2.Mat): Image to process (BGR format).
            draw (bool): Flag to draw landmarks on the image.

        Returns:
            cv2.Mat: Image with or without drawn hand landmarks.
        """
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(img_rgb)

        if self.results.multi_hand_landmarks:
            for hand_lms in self.results.multi_hand_landmarks:
                if draw:
                    self.mp_draw.draw_landmarks(img, hand_lms, self.mp_hands.HAND_CONNECTIONS)
        return img

    def find_position(self, img: cv2.Mat, hand_no: int = 0, draw: bool = True) -> List[List[int]]:
        """
        Finds the 2D coordinates of hand landmarks.

        Args:
            img (cv2.Mat): Image to extract dimensions.
            hand_no (int): Index of the hand if multiple hands are detected.
            draw (bool): Flag to draw circles on landmarks.

        Returns:
            List[List[int]]: A list containing [id, x, y] for all 21 landmarks.
        """
        self.lm_list = []
        if self.results and self.results.multi_hand_landmarks:
            if len(self.results.multi_hand_landmarks) > hand_no:
                my_hand = self.results.multi_hand_landmarks[hand_no]
                h, w, c = img.shape
                for id, lm in enumerate(my_hand.landmark):
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    self.lm_list.append([id, cx, cy])
                    if draw:
                        cv2.circle(img, (cx, cy), 5, (255, 0, 255), cv2.FILLED)
        return self.lm_list

    def fingers_up(self) -> List[int]:
        """
        Checks which fingers are up based on landmark coordinates.

        Returns:
            List[int]: A list of 5 integers (0 or 1) representing [Thumb, Index, Middle, Ring, Pinky] state. 1 means up.
        """
        fingers = []
        if not self.lm_list:
            return fingers

        # Thumb: Check if the thumb tip is to the right/left of the thumb IP joint
        # Assuming right hand for simplicity in this logic; logic might need inversion for left hand
        if self.lm_list[self.tip_ids[0]][1] > self.lm_list[self.tip_ids[0] - 1][1]:
            fingers.append(1)
        else:
            fingers.append(0)

        # 4 Fingers: Check if the tip is higher (lower y value) than the PIP joint
        for id in range(1, 5):
            if self.lm_list[self.tip_ids[id]][2] < self.lm_list[self.tip_ids[id] - 2][2]:
                fingers.append(1)
            else:
                fingers.append(0)

        return fingers

    def find_distance(self, p1: int, p2: int, img: cv2.Mat = None, draw: bool = True) -> Tuple[float, cv2.Mat, List[int]]:
        """
        Finds the Euclidean distance between two specific landmarks.

        Args:
            p1 (int): ID of the first landmark.
            p2 (int): ID of the second landmark.
            img (cv2.Mat, optional): Image to draw on. Defaults to None.
            draw (bool): Flag to draw the distance line.

        Returns:
            Tuple[float, cv2.Mat, List[int]]: Distance, image with drawn line, and line information [x1, y1, x2, y2, cx, cy].
        """
        if not self.lm_list or len(self.lm_list) <= max(p1, p2):
            return 0.0, img, []

        x1, y1 = self.lm_list[p1][1], self.lm_list[p1][2]
        x2, y2 = self.lm_list[p2][1], self.lm_list[p2][2]
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

        if draw and img is not None:
            cv2.circle(img, (x1, y1), 10, (255, 0, 255), cv2.FILLED)
            cv2.circle(img, (x2, y2), 10, (255, 0, 255), cv2.FILLED)
            cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)
            cv2.circle(img, (cx, cy), 10, (0, 0, 255), cv2.FILLED)

        length = math.hypot(x2 - x1, y2 - y1)
        return length, img, [x1, y1, x2, y2, cx, cy]


def main():
    """
    Main function to test the Hand Tracking module independently.
    """
    import time
    cap = cv2.VideoCapture(0)
    detector = HandDetector()
    p_time = 0

    while True:
        success, img = cap.read()
        if not success:
            break

        img = detector.find_hands(img)
        lm_list = detector.find_position(img, draw=False)
        
        if len(lm_list) != 0:
            print("Index finger tip coords:", lm_list[8])
            fingers = detector.fingers_up()
            print("Fingers up:", fingers)

        c_time = time.time()
        fps = 1 / (c_time - p_time)
        p_time = c_time

        cv2.putText(img, f'FPS: {int(fps)}', (10, 70), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)
        cv2.imshow("Image", img)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
