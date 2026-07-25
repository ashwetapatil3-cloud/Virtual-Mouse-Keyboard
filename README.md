# AI Virtual Mouse and Keyboard using Hand Gesture Recognition

An AI-powered Virtual Mouse and Virtual Keyboard system built using Python, OpenCV, and MediaPipe. This project allows you to control your computer entirely without physical input devices by utilizing real-time hand gesture recognition.

## 🌟 Features (Resume-Worthy)
- **🖱️ AI Virtual Mouse**: Control your OS cursor with your index finger.
- **⌨️ AI Virtual Keyboard**: Fully functional on-screen keyboard with typing capabilities.
- **✋ Hand Gesture Recognition**: Advanced finger tracking via MediaPipe.
- **👆 Cursor Control**: Smooth cursor movement with a moving average filter.
- **👌 Left & Right Click**: Perform clicks via natural pinch gestures.
- **✌️ Double Click**: Specific gestures mapped to double clicking.
- **🤏 Drag & Drop**: Seamlessly drag and drop items by holding a pinch.
- **📜 Scrolling**: Scroll web pages and documents using two fingers.
- **🔊 Volume Control**: Adjust system volume dynamically based on finger distance.
- **💡 Brightness Control**: Adjust screen brightness via hand gestures.
- **📸 Screenshot Capture**: Take screenshots without touching your keyboard.
- **🌐 Open Browser**: Launch your default web browser instantly.
- **🧮 Launch Calculator**: Open the system calculator with a 3-finger gesture.
- **⚡ Real-Time Performance**: Optimized for 30-60 FPS with PyAutoGUI failsafes managed.
- **🎨 Modern OpenCV Interface**: Interactive overlay displaying FPS, current mode, and gesture state.

## 🛠️ Libraries Used
- **Python 3.13+**
- **OpenCV** (`opencv-python`): For camera feed and image processing.
- **MediaPipe**: For robust, real-time hand landmark detection.
- **PyAutoGUI**: For programmatic control of the OS mouse and keyboard.
- **NumPy**: For mathematical interpolations and mapping.
- **Autopy / ScreenInfo** (Optional): Included for alternative OS-level interactions.

## ⚙️ Installation

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd Virtual-Mouse-Keyboard
   ```

2. **Install the required dependencies:**
   Make sure you have Python 3.13+ installed. Then run:
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 How to Run

Execute the main application script:
```bash
python main.py
```
*Note: Make sure your webcam is connected and accessible.*

## 🎮 Controls & Gestures

### Global Gestures (Works Anywhere)
*   **Open Palm (All 5 fingers up)**: Toggle between `MOUSE MODE` and `KEYBOARD MODE`.
*   **Fist (All fingers down)**: Pause tracking.
*   **Shaka Sign (Thumb & Pinky up)**: Open Web Browser.
*   **Three Fingers (Index, Middle, Ring up)**: Open Calculator.
*   **Camera Pose (Thumb, Index, Middle up)**: Take Screenshot.

### MOUSE MODE
*   **Index Finger Up**: Move cursor smoothly across the screen.
*   **Pinch (Thumb & Index together)**: Left Click.
*   **Pinch and Hold**: Start Drag & Drop.
*   **Pinch (Thumb & Middle together)**: Right Click.
*   **Index & Middle Up (Apart)**: Scroll mode (move hand up/down to scroll).
*   **Index & Middle Up (Pinched)**: Double Click.
*   **Spider-man (Thumb, Index, Pinky up)**: Volume control (adjust distance between thumb and index).
*   **Thumb, Index, Ring up**: Brightness control (adjust distance between thumb and index).

### KEYBOARD MODE
*   **Hover**: Move your index finger over a virtual key.
*   **Type**: Pinch (Thumb & Index) while hovering over a key to type it.

## 📸 Screenshots
*(Save your screenshots in the `screenshots/` directory and link them here)*
- `screenshots/mouse_mode.png`
- `screenshots/keyboard_mode.png`

## 🔮 Future Improvements
- **Dynamic Hand Scaling**: Automatically adjust the `pinch_threshold` based on the size of the detected hand bounding box.
- **Multi-Hand Support**: Use one hand for cursor movement and the other for clicking/scrolling simultaneously.
- **Custom Gesture Training**: Allow users to record and map custom gestures using a small neural network classifier (e.g., SVM or KNN on top of landmarks).
- **GUI Settings Menu**: Build a Tkinter or PyQt interface to adjust smoothing, thresholds, and colors dynamically instead of editing `config.py`.

---
*Developed with modular, object-oriented architecture and PEP8 formatting.*
