"""
Configuration Module
Stores global constants and settings for the application.
"""
import cv2

# Camera Settings (Requested Resolution)
CAM_WIDTH = 1280
CAM_HEIGHT = 720

# Mouse Settings
SMOOTHING = 5.0
FRAME_REDUCTION = 100
PINCH_THRESHOLD = 40

# UI Colors (BGR format for OpenCV)
COLOR_PRIMARY = (255, 0, 255)      # Magenta
COLOR_SECONDARY = (255, 255, 255)  # White
COLOR_BACKGROUND = (40, 40, 40)    # Dark Gray
COLOR_SUCCESS = (0, 255, 0)        # Green

# Font Settings
FONT = cv2.FONT_HERSHEY_PLAIN
