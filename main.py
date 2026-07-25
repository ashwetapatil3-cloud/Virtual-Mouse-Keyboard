"""
Main Application Module
Initializes camera, orchestrates modules, and renders the UI.
"""
import cv2
import time
import pyautogui
from enum import Enum

from hand_tracking import HandDetector
from gestures import GestureRecognizer, Gesture
from mouse import VirtualMouse
from keyboard import VirtualKeyboard
from utils import SystemController
import config


class Mode(Enum):
    MOUSE = "MOUSE MODE"
    KEYBOARD = "KEYBOARD MODE"


def main():
    # Setup Camera
    cap = cv2.VideoCapture(0)
    cap.set(3, config.CAM_WIDTH)
    cap.set(4, config.CAM_HEIGHT)
    
    # Fetch actual camera dimensions (in case requested resolution is not supported)
    actual_cam_w = int(cap.get(3))
    actual_cam_h = int(cap.get(4))
    
    # Get dynamic screen size for accurate mouse mapping
    screen_w, screen_h = pyautogui.size()

    # Initialize Modules
    detector = HandDetector(detection_con=0.8, max_hands=1)
    recognizer = GestureRecognizer(pinch_threshold=config.PINCH_THRESHOLD)
    
    mouse_ctrl = VirtualMouse(actual_cam_w, actual_cam_h, screen_w, screen_h, 
                              smoothing=config.SMOOTHING, frame_reduction=config.FRAME_REDUCTION)
                              
    keyboard_ctrl = VirtualKeyboard(actual_cam_w, actual_cam_h)
    sys_ctrl = SystemController()

    current_mode = Mode.MOUSE
    p_time = 0
    
    # Debounce timers for system actions to prevent spamming
    last_mode_switch = 0
    last_app_launch = 0

    while True:
        success, img = cap.read()
        if not success:
            print("Failed to capture image from camera.")
            break
            
        # Flip the image horizontally for a selfie-view display
        img = cv2.flip(img, 1)
        
        # 1. Detect Hands
        img = detector.find_hands(img, draw=True)
        lm_list = detector.find_position(img, draw=False)
        fingers = detector.fingers_up()
        
        gesture = Gesture.NEUTRAL
        dist = 0.0
        
        if lm_list:
            # 2. Recognize Gesture
            gesture, dist = recognizer.recognize(fingers, lm_list, detector)
            
            # Index finger tip coordinates are frequently used
            index_x, index_y = lm_list[8][1], lm_list[8][2]
            
            # --- GLOBAL GESTURES (Work in any mode) ---
            if gesture == Gesture.SWITCH_MODE:
                if time.time() - last_mode_switch > 1.0: # 1 second cooldown
                    current_mode = Mode.KEYBOARD if current_mode == Mode.MOUSE else Mode.MOUSE
                    last_mode_switch = time.time()
                    
            elif gesture == Gesture.PAUSE:
                pass # Do nothing, tracking is effectively paused for this frame
                
            elif gesture == Gesture.BROWSER:
                if time.time() - last_app_launch > 2.0: # 2 second cooldown
                    sys_ctrl.open_browser()
                    last_app_launch = time.time()
                    
            elif gesture == Gesture.CALCULATOR:
                if time.time() - last_app_launch > 2.0:
                    sys_ctrl.launch_calculator()
                    last_app_launch = time.time()
                    
            elif gesture == Gesture.SCREENSHOT:
                if time.time() - last_app_launch > 2.0:
                    img_screenshot = pyautogui.screenshot()
                    img_screenshot.save(f"screenshot_{int(time.time())}.png")
                    last_app_launch = time.time()
                    
            # --- MODE SPECIFIC LOGIC ---
            elif current_mode == Mode.MOUSE:
                if gesture == Gesture.VOLUME_CTRL:
                    sys_ctrl.control_volume(dist)
                else:
                    sys_ctrl.reset_volume_state()
                    
                if gesture == Gesture.BRIGHTNESS_CTRL:
                    sys_ctrl.control_brightness(dist)
                else:
                    sys_ctrl.reset_brightness_state()
                    
                mouse_ctrl.execute_gesture(gesture, index_x, index_y)
                
            elif current_mode == Mode.KEYBOARD:
                is_clicking = (gesture == Gesture.LEFT_CLICK)
                keyboard_ctrl.process_keystroke([index_x, index_y], is_clicking, img)

        else:
            # Hand lost; reset states to prevent erratic behavior when hand reappears
            sys_ctrl.reset_volume_state()
            sys_ctrl.reset_brightness_state()
            mouse_ctrl.execute_gesture(Gesture.NEUTRAL, 0, 0) 
        
        # 3. UI RENDERING
        if current_mode == Mode.MOUSE:
            # Draw active mouse area bounding box
            cv2.rectangle(img, (config.FRAME_REDUCTION, config.FRAME_REDUCTION),
                          (actual_cam_w - config.FRAME_REDUCTION, actual_cam_h - config.FRAME_REDUCTION),
                          config.COLOR_PRIMARY, 2)
        else:
            # Draw Virtual Keyboard
            if lm_list:
                img = keyboard_ctrl.draw(img, [lm_list[8][1], lm_list[8][2]])
            else:
                img = keyboard_ctrl.draw(img)

        # Calculate FPS
        c_time = time.time()
        fps = 1 / (c_time - p_time) if c_time != p_time else 0
        p_time = c_time

        # Draw UI overlay info bar at the top
        cv2.rectangle(img, (0, 0), (actual_cam_w, 50), config.COLOR_BACKGROUND, cv2.FILLED)
        
        # Display Info
        cv2.putText(img, f'FPS: {int(fps)}', (20, 35), config.FONT, 2, config.COLOR_SUCCESS, 2)
        cv2.putText(img, f'|  {current_mode.value}', (200, 35), config.FONT, 2, config.COLOR_SECONDARY, 2)
        
        # Only show gesture text if a hand is detected
        if lm_list:
            cv2.putText(img, f'|  GESTURE: {gesture.value}', (550, 35), config.FONT, 2, config.COLOR_PRIMARY, 2)
        
        # Show final image
        cv2.imshow("AI Virtual Mouse & Keyboard", img)

        # Exit on 'Esc' key
        if cv2.waitKey(1) & 0xFF == 27:
            break

    # Cleanup
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
