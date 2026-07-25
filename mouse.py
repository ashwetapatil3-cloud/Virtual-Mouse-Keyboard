"""
Virtual Mouse Module
Handles cursor movement, clicks, dragging, scrolling, and coordinate smoothing.
"""

import pyautogui
import numpy as np
import time
from gestures import Gesture

# Disable failsafe to prevent crashes if cursor hits the screen corner rapidly
pyautogui.FAILSAFE = False
# Remove delay between pyautogui actions for real-time performance
pyautogui.PAUSE = 0


class VirtualMouse:
    """
    Virtual Mouse controller that translates hand coordinates into OS mouse commands.
    """

    def __init__(self, cam_w: int = 640, cam_h: int = 480, screen_w: int = 1920, screen_h: int = 1080,
                 smoothing: float = 5.0, frame_reduction: int = 100):
        """
        Initializes the Virtual Mouse.
        
        Args:
            cam_w (int): Camera frame width.
            cam_h (int): Camera frame height.
            screen_w (int): Screen width (can be fetched dynamically later).
            screen_h (int): Screen height.
            smoothing (float): Factor for cursor smoothing (higher = smoother but slower).
            frame_reduction (int): Margin around camera frame to allow reaching screen edges easily.
        """
        self.cam_w = cam_w
        self.cam_h = cam_h
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.smoothing = smoothing
        self.frame_reduction = frame_reduction
        
        # Variables for moving average filter (smoothing)
        self.prev_x, self.prev_y = 0, 0
        self.curr_x, self.curr_y = 0, 0
        
        # State variables for drag and drop
        self.is_dragging = False
        self.pinch_start_time = 0
        self.drag_delay = 0.3  # Seconds before a pinch turns into a drag
        
        # State variables for scrolling
        self.prev_scroll_y = 0

        # Click debouncing timers
        self.last_right_click = 0
        self.last_double_click = 0
        self.click_cooldown = 0.5  # Seconds to wait between rapid discrete clicks

    def _apply_smoothing(self, target_x: float, target_y: float) -> tuple[int, int]:
        """
        Applies a moving average filter for smooth cursor movement.
        """
        self.curr_x = self.prev_x + (target_x - self.prev_x) / self.smoothing
        self.curr_y = self.prev_y + (target_y - self.prev_y) / self.smoothing
        self.prev_x, self.prev_y = self.curr_x, self.curr_y
        return int(self.curr_x), int(self.curr_y)

    def move_cursor(self, tip_x: int, tip_y: int):
        """
        Maps camera coordinates to screen coordinates, applies smoothing, and moves the mouse.
        """
        # Interpolate coordinates based on reduced active frame area
        # This allows the user to reach the edges of the monitor without moving their hand out of the camera's view
        x_mapped = np.interp(tip_x, (self.frame_reduction, self.cam_w - self.frame_reduction), (0, self.screen_w))
        y_mapped = np.interp(tip_y, (self.frame_reduction, self.cam_h - self.frame_reduction), (0, self.screen_h))
        
        # Apply smoothing
        sm_x, sm_y = self._apply_smoothing(x_mapped, y_mapped)
        
        try:
            pyautogui.moveTo(sm_x, sm_y)
        except Exception as e:
            print(f"Mouse move error: {e}")

    def execute_gesture(self, gesture: Gesture, index_x: int, index_y: int):
        """
        Executes the appropriate mouse action based on the identified gesture.
        
        Args:
            gesture (Gesture): The recognized gesture enum.
            index_x (int): X coordinate of index finger tip (for movement/scrolling).
            index_y (int): Y coordinate of index finger tip (for movement/scrolling).
        """
        # 1. MOVEMENT LOGIC
        # We want the cursor to move even if we are dragging or clicking
        if gesture in [Gesture.MOVE_CURSOR, Gesture.LEFT_CLICK, Gesture.DRAG]:
            self.move_cursor(index_x, index_y)
            
        # 2. LEFT CLICK & DRAG LOGIC (Time-based differentiation)
        if gesture == Gesture.LEFT_CLICK:
            if self.pinch_start_time == 0:
                self.pinch_start_time = time.time()
            elif time.time() - self.pinch_start_time > self.drag_delay:
                if not self.is_dragging:
                    pyautogui.mouseDown()
                    self.is_dragging = True
        else:
            if self.pinch_start_time != 0:
                # If released before drag delay, register as a standard left click
                if time.time() - self.pinch_start_time <= self.drag_delay:
                    pyautogui.click()
                self.pinch_start_time = 0
                
            if self.is_dragging:
                pyautogui.mouseUp()
                self.is_dragging = False

        # 3. RIGHT CLICK LOGIC
        if gesture == Gesture.RIGHT_CLICK:
            if time.time() - self.last_right_click > self.click_cooldown:
                pyautogui.rightClick()
                self.last_right_click = time.time()

        # 4. DOUBLE CLICK LOGIC
        if gesture == Gesture.DOUBLE_CLICK:
             if time.time() - self.last_double_click > self.click_cooldown:
                pyautogui.doubleClick()
                self.last_double_click = time.time()

        # 5. SCROLL LOGIC
        if gesture == Gesture.SCROLL:
            if self.prev_scroll_y != 0:
                # Calculate vertical displacement
                diff = index_y - self.prev_scroll_y
                if abs(diff) > 5: # Threshold to prevent micro-jitter scrolling
                    # PyAutoGUI scrolling: Positive is UP, Negative is DOWN.
                    # Moving fingers UP physically means index_y decreases, so diff is negative.
                    # Thus we invert diff to scroll up naturally.
                    scroll_amount = -diff * 4 
                    pyautogui.scroll(int(scroll_amount))
            self.prev_scroll_y = index_y
        else:
            self.prev_scroll_y = 0
