"""
Utilities Module
Contains helper functions for system controls like volume, brightness, and launching apps.
"""
import os
import subprocess
import pyautogui
import numpy as np


class SystemController:
    """
    Handles OS-level system actions based on distance values provided by gestures.
    """
    def __init__(self):
        self.prev_vol_dist = 0
        self.prev_bright_dist = 0

    def control_volume(self, distance: float):
        """Controls volume by pressing up/down based on relative distance change."""
        if self.prev_vol_dist != 0:
            diff = distance - self.prev_vol_dist
            if diff > 10:
                pyautogui.press('volumeup')
                self.prev_vol_dist = distance
            elif diff < -10:
                pyautogui.press('volumedown')
                self.prev_vol_dist = distance
        else:
            self.prev_vol_dist = distance
            
    def reset_volume_state(self):
        """Resets the state to prevent sudden jumps when the hand reappears."""
        self.prev_vol_dist = 0

    def control_brightness(self, distance: float):
        """Controls brightness using powershell on Windows."""
        # Map distance (approx 20 to 200) to brightness (0 to 100)
        level = int(np.interp(distance, [20, 200], [0, 100]))
        
        # Prevent spamming powershell every frame, only do it if change is significant
        if abs(distance - self.prev_bright_dist) > 15:
            try:
                cmd = f"powershell (Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1, {level})"
                subprocess.Popen(cmd, shell=True, creationflags=subprocess.CREATE_NO_WINDOW)
                self.prev_bright_dist = distance
            except Exception as e:
                print(f"Brightness control error: {e}")

    def reset_brightness_state(self):
        """Resets the state to prevent sudden jumps."""
        self.prev_bright_dist = 0

    def open_browser(self):
        """Launches the default web browser."""
        os.system("start https://www.google.com")

    def launch_calculator(self):
        """Launches the Windows calculator."""
        os.system("calc")
