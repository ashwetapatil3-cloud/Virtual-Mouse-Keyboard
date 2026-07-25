"""
Gesture Recognition Module
Analyzes hand landmarks and finger states to identify specific gestures.
"""

from typing import List, Tuple, Any
from enum import Enum
import math

class Gesture(Enum):
    NEUTRAL = "NEUTRAL"
    MOVE_CURSOR = "MOVE_CURSOR"
    LEFT_CLICK = "LEFT_CLICK"
    RIGHT_CLICK = "RIGHT_CLICK"
    DOUBLE_CLICK = "DOUBLE_CLICK"
    SCROLL = "SCROLL"
    DRAG = "DRAG"
    VOLUME_CTRL = "VOLUME_CTRL"
    BRIGHTNESS_CTRL = "BRIGHTNESS_CTRL"
    SWITCH_MODE = "SWITCH_MODE"
    PAUSE = "PAUSE"
    SCREENSHOT = "SCREENSHOT"
    BROWSER = "BROWSER"
    CALCULATOR = "CALCULATOR"


class GestureRecognizer:
    """
    Class to recognize various hand gestures based on finger states and landmark distances.
    """

    def __init__(self, pinch_threshold: int = 40):
        """
        Initializes the GestureRecognizer.
        
        Args:
            pinch_threshold (int): Distance in pixels to consider fingers 'pinched'.
        """
        self.pinch_threshold = pinch_threshold

    def recognize(self, fingers: List[int], lm_list: List[List[int]], detector: Any) -> Tuple[Gesture, float]:
        """
        Recognizes the gesture based on finger states and landmark distances.
        
        Args:
            fingers (List[int]): Array of 5 integers representing finger states (1=up, 0=down).
            lm_list (List[List[int]]): 2D coordinates of all 21 landmarks.
            detector (HandDetector): Instance of HandDetector to calculate distances.
            
        Returns:
            Tuple[Gesture, float]: The recognized gesture and an optional value (like pinch distance).
        """
        if not fingers or not lm_list:
            return Gesture.NEUTRAL, 0.0

        thumb, index, middle, ring, pinky = fingers

        # 1. PAUSE: Fist (All fingers down)
        if fingers == [0, 0, 0, 0, 0]:
            return Gesture.PAUSE, 0.0

        # 2. SWITCH_MODE: Open Palm (All fingers up)
        if fingers == [1, 1, 1, 1, 1]:
            return Gesture.SWITCH_MODE, 0.0

        # 3. BROWSER: Shaka sign (Thumb and Pinky up, others down)
        if fingers == [1, 0, 0, 0, 1]:
            return Gesture.BROWSER, 0.0

        # 4. CALCULATOR: Three fingers up (Index, Middle, Ring)
        if fingers == [0, 1, 1, 1, 0]:
            return Gesture.CALCULATOR, 0.0

        # 5. SCREENSHOT: Thumb, Index, Middle up (like a gun/camera gesture)
        if fingers == [1, 1, 1, 0, 0]:
            return Gesture.SCREENSHOT, 0.0

        # 6. VOLUME_CTRL: Thumb, Index, and Pinky up (Spider-man). 
        # Returns distance between Thumb and Index for volume level.
        if fingers == [1, 1, 0, 0, 1]:
            length, _, _ = detector.find_distance(4, 8, draw=False)
            return Gesture.VOLUME_CTRL, length

        # 7. BRIGHTNESS_CTRL: Thumb, Index, and Ring up.
        # Returns distance between Thumb and Index for brightness level.
        if fingers == [1, 1, 0, 1, 0]:
            length, _, _ = detector.find_distance(4, 8, draw=False)
            return Gesture.BRIGHTNESS_CTRL, length

        # 8. SCROLL & DOUBLE_CLICK: Index and Middle up
        if fingers == [0, 1, 1, 0, 0] or fingers == [1, 1, 1, 0, 0]:  # Thumb state might vary
            # Check distance between Index and Middle for double click
            length, _, _ = detector.find_distance(8, 12, draw=False)
            if length < self.pinch_threshold:
                return Gesture.DOUBLE_CLICK, length
            return Gesture.SCROLL, 0.0

        # 9. LEFT_CLICK & MOVE_CURSOR & DRAG: Index up (or Thumb + Index up)
        if index == 1 and middle == 0 and ring == 0 and pinky == 0:
            length, _, _ = detector.find_distance(4, 8, draw=False)
            if length < self.pinch_threshold:
                # When pinched, it's either a quick click or drag (handled by time in mouse module)
                return Gesture.LEFT_CLICK, length
            return Gesture.MOVE_CURSOR, 0.0

        # 10. RIGHT_CLICK: Thumb and Middle pinched
        if thumb == 1 and middle == 1 and index == 0 and ring == 0 and pinky == 0:
            length, _, _ = detector.find_distance(4, 12, draw=False)
            if length < self.pinch_threshold:
                return Gesture.RIGHT_CLICK, length

        return Gesture.NEUTRAL, 0.0
