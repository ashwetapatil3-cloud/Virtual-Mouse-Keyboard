"""
Virtual Keyboard Module
Handles rendering an on-screen keyboard and processing keystrokes via hand gestures.
"""

import cv2
import pyautogui
import time
try:
    import winsound
except ImportError:
    winsound = None  # Fallback for non-Windows environments

from typing import List


class Button:
    """
    Represents a single key/button on the virtual keyboard.
    """
    def __init__(self, pos: List[int], text: str, size: List[int]):
        self.pos = pos
        self.size = size
        self.text = text


class VirtualKeyboard:
    """
    On-screen virtual keyboard controlled by index finger position and pinch gestures.
    """
    def __init__(self, cam_w: int = 1280, cam_h: int = 720):
        """
        Initializes the Virtual Keyboard with dynamic sizing based on camera resolution.
        """
        self.cam_w = cam_w
        self.cam_h = cam_h
        
        # Standard QWERTY layout
        self.keys = [
            ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "Bksp"],
            ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P", "Caps"],
            ["A", "S", "D", "F", "G", "H", "J", "K", "L", ";", "Enter"],
            ["Z", "X", "C", "V", "B", "N", "M", ",", ".", "/", "Shift"],
            ["Space"]
        ]
        
        self.button_list = []
        self.is_caps = False
        self.last_click_time = 0
        self.click_cooldown = 0.5  # Seconds between clicks to prevent double typing

        # Dynamic sizing calculations to ensure keyboard fits the screen
        self.btn_w = int(self.cam_w * 0.07)
        self.btn_h = int(self.cam_h * 0.12)
        self.spacing = int(self.cam_w * 0.015)
        
        self.start_x = int(self.cam_w * 0.05)
        self.start_y = int(self.cam_h * 0.4)  # Draw starting at 40% height of the frame

        self._create_buttons()

    def _create_buttons(self):
        """
        Calculates positions and sizes for all buttons in the layout.
        """
        self.button_list = []
        for i, row in enumerate(self.keys):
            for j, key in enumerate(row):
                x = self.start_x + j * (self.btn_w + self.spacing)
                y = self.start_y + i * (self.btn_h + self.spacing)
                
                # Dynamic width for special keys
                w = self.btn_w
                if key in ["Bksp", "Caps", "Enter", "Shift"]:
                    w = int(self.btn_w * 1.5)
                elif key == "Space":
                    # Spacebar is much wider and positioned in the middle
                    x = self.start_x + 3 * (self.btn_w + self.spacing)
                    w = int(self.btn_w * 5 + self.spacing * 4)
                
                self.button_list.append(Button([x, y], key, [w, self.btn_h]))

    def draw(self, img: cv2.Mat, index_tip: List[int] = None) -> cv2.Mat:
        """
        Draws the keyboard on the image. Adds hover effects if index_tip is provided.
        
        Args:
            img (cv2.Mat): The OpenCV frame.
            index_tip (List[int]): [x, y] coordinates of the index finger.
            
        Returns:
            cv2.Mat: Image with the keyboard drawn.
        """
        # Draw semi-transparent background for the keyboard area
        overlay = img.copy()
        cv2.rectangle(overlay, (0, self.start_y - 20), (self.cam_w, self.cam_h), (0, 0, 0), cv2.FILLED)
        img = cv2.addWeighted(overlay, 0.4, img, 0.6, 0)

        for button in self.button_list:
            x, y = button.pos
            w, h = button.size
            
            # Default colors (Modern dark theme)
            bg_color = (60, 60, 60)
            text_color = (255, 255, 255)
            
            # Hover effect
            if index_tip:
                ix, iy = index_tip
                if x < ix < x + w and y < iy < y + h:
                    bg_color = (150, 150, 150)  # Lighter on hover
            
            # Handle Caps Lock visual state
            if button.text == "Caps" and self.is_caps:
                bg_color = (0, 200, 0) # Green if active

            # Draw button background and border
            cv2.rectangle(img, button.pos, (x + w, y + h), bg_color, cv2.FILLED)
            cv2.rectangle(img, button.pos, (x + w, y + h), (100, 100, 100), 2)
            
            # Adjust font size based on button size and text length
            font_scale = w / 70.0 if len(button.text) <= 2 else w / 100.0
            thickness = max(2, int(w / 35))
            
            # Determine text case
            text = button.text
            if len(text) == 1 and text.isalpha():
                text = text.upper() if self.is_caps else text.lower()
                
            # Calculate text placement to center it
            (text_w, text_h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_PLAIN, font_scale, thickness)
            text_x = x + (w - text_w) // 2
            text_y = y + (h + text_h) // 2
            
            cv2.putText(img, text, (text_x, text_y), cv2.FONT_HERSHEY_PLAIN, font_scale, text_color, thickness)
            
        return img

    def process_keystroke(self, index_tip: List[int], is_clicking: bool, img: cv2.Mat):
        """
        Checks if a key is pressed based on index position and click state.
        
        Args:
            index_tip (List[int]): [x, y] coordinates of the index finger.
            is_clicking (bool): True if a click gesture (e.g., pinch) is detected.
            img (cv2.Mat): Image to draw visual click feedback on.
        """
        if not is_clicking or time.time() - self.last_click_time < self.click_cooldown:
            return

        ix, iy = index_tip
        for button in self.button_list:
            x, y = button.pos
            w, h = button.size
            
            if x < ix < x + w and y < iy < y + h:
                # Key pressed!
                self._type_key(button.text)
                
                # Visual Feedback: Flash the button white
                cv2.rectangle(img, button.pos, (x + w, y + h), (255, 255, 255), cv2.FILLED)
                
                # Audio Feedback
                if winsound:
                    try:
                        winsound.Beep(500, 100) # freq=500Hz, duration=100ms
                    except Exception:
                        pass
                
                self.last_click_time = time.time()
                break

    def _type_key(self, key_text: str):
        """
        Executes the PyAutoGUI command to type the corresponding key.
        """
        if key_text == "Bksp":
            pyautogui.press('backspace')
        elif key_text == "Enter":
            pyautogui.press('enter')
        elif key_text == "Space":
            pyautogui.press('space')
        elif key_text == "Shift":
            pyautogui.press('shift')
        elif key_text == "Caps":
            self.is_caps = not self.is_caps
        else:
            # Type normal character
            char_to_type = key_text.upper() if self.is_caps else key_text.lower()
            pyautogui.write(char_to_type)
