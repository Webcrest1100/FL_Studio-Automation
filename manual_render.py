import os
import time
import subprocess
import psutil
import win32gui
import win32con
import keyboard
import pyautogui
import pyperclip
import re
import json
import pytesseract
import pyautogui
from PIL import Image

PRESETS_DIR = r"D:\Missing Sounds\User\Correct\Correct FXP\Fx"
OUTPUT_DIR = r"D:\Zenology\Presets"
FL_PATH = r"C:\Program Files\Image-Line\FL Studio 21\FL64.exe"
CALIBRATION_FILE = "fl_calibration.json"
FILE_EXTS = (".fxp", ".nmsv", ".xps")
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
region = (450, 150, 600, 400)


def default_calibration():
    return {
        "CHANNEL_RACK_PLUS_BTN": (523, 192),
        "SERUM_PLUGIN_POS": (692, 654),
        "SERUM_MENU_BTN": (1214, 271),
        "SERUM_LOAD_PRESET_OPTION": (1235, 89),
        "PIANO_ROLL_BTN": (993, 63),
        "CLICK_ADD_PATTERN": (915, 60),
        # C4
        "PIANO_ROLL_GRID_SCROLL_VERTICAL_C4": (1355, 322),
        "PIANO_ROLL_GRID_CLICK_C4": (447, 388),
        "PIANO_ROLL_GRID_DRAG_CLICK_C4": (495, 396),
        "PIANO_ROLL_GRID_START_C4": (495, 396),
        "PIXELS_PER_OCTAVE_C4": 100,
        # C5
        "PIANO_ROLL_GRID_SCROLL_HORIZONTAL_C5": (1107, 115),
        "PIANO_ROLL_GRID_CLICK_C5": (453, 176),
        # C6
        "PIANO_ROLL_GRID_SCROLL_VERTICAL_C6": (1353, 420),
        "PIANO_ROLL_GRID_CLICK_C6": (450, 197),
        "PIXELS_PER_OCTAVE_C6": 50,
        # Playlist & export
        "PIANO_ROLL_17BAR_POS": (20000, 50),
        "PLAYLIST_BUTTON": (943, 55),
        "PLAYLIST_SELECT_C4": (421, 162),
        "PLAYLIST_PASTE_C4_TRACK1": (646, 173),
        "PLAYLIST_SELECT_C5": (420, 190),
        "PLAYLIST_PASTE_C5_TRACK2": (648, 232),
        "PLAYLIST_SELECT_C6": (421, 227),
        "PLAYLIST_PASTE_C6_TRACK3": (646, 284),
        "PLAYLIST_MUTE_TRACK1": (629, 195),
        "PLAYLIST_MUTE_TRACK2": (630, 251),
        "PLAYLIST_MUTE_TRACK3": (629, 310),
        "DIRECTORY_DIALOG_FILENAME_INPUT": (211, 377),
        "DIRECTORY_DIALOG_OPEN_BTN": (514, 442),
        "DIRECTORY_DIALOG_SAVE_BTN": (514, 442),
        "EXPORT_MODE_BTN": (570, 123),
        "EXPORT_MODE_FULL_OPTION": (560, 142),
        "EXPORT_START_BTN": (860, 637),
    }


calibration = default_calibration()


def save_calibration():
    with open(CALIBRATION_FILE, "w") as f:
        json.dump(calibration, f)
    print("Calibration saved to", CALIBRATION_FILE)


def load_calibration():
    if os.path.exists(CALIBRATION_FILE):
        with open(CALIBRATION_FILE) as f:
            data = json.load(f)
        for k, v in data.items():
            calibration[k] = tuple(v) if isinstance(v, list) else v
        print("Calibration loaded.")
        return True
    print("No calibration file found.")
    return False


def calibrate():
    print("\n=== CALIBRATION MODE ===")
    print("Move mouse to each position and press SPACE (ESC to cancel).\n")
    steps = [
        ("CHANNEL_RACK_PLUS_BTN", "Channel Rack + button"),
        ("SERUM_PLUGIN_POS", "Serum in plugin list"),
        ("SERUM_MENU_BTN", "Serum menu button"),
        ("SERUM_LOAD_PRESET_OPTION", "Serum Load Preset"),
        ("PIANO_ROLL_BTN", "Piano Roll button"),
        ("CLICK_ADD_PATTERN", "Playlist + button"),
        ("PIANO_ROLL_GRID_SCROLL_VERTICAL_C4", "C4 vertical scroll handle"),
        ("PIANO_ROLL_GRID_CLICK_C4", "C4 grid click"),
        ("PIANO_ROLL_GRID_DRAG_CLICK_C4", "C4 grid drag start"),
        ("PIANO_ROLL_GRID_START_C4", "C4 grid start"),
        ("PIANO_ROLL_GRID_SCROLL_HORIZONTAL_C5", "C5 horizontal scroll handle"),
        ("PIANO_ROLL_GRID_CLICK_C5", "C5 grid click"),
        ("PIANO_ROLL_GRID_SCROLL_VERTICAL_C6", "C6 vertical scroll handle"),
        ("PIANO_ROLL_GRID_CLICK_C6", "C6 grid click"),
        ("PIANO_ROLL_17BAR_POS", "17-bar end position"),
        ("PLAYLIST_BUTTON", "Playlist view button"),
        ("PLAYLIST_SELECT_C4", "Select C4"),
        ("PLAYLIST_PASTE_C4_TRACK1", "Paste C4 to track1"),
        ("PLAYLIST_SELECT_C5", "Select C5"),
        ("PLAYLIST_PASTE_C5_TRACK2", "Paste C5 to track2"),
        ("PLAYLIST_SELECT_C6", "Select C6"),
        ("PLAYLIST_PASTE_C6_TRACK3", "Paste C6 to track3"),
        ("PLAYLIST_MUTE_TRACK1", "Mute track1"),
        ("PLAYLIST_MUTE_TRACK2", "Mute track2"),
        ("PLAYLIST_MUTE_TRACK3", "Mute track3"),
        ("DIRECTORY_DIALOG_FILENAME_INPUT", "Filename input in dialog"),
        ("DIRECTORY_DIALOG_OPEN_BTN", "Dialog Open button"),
        ("DIRECTORY_DIALOG_SAVE_BTN", "Dialog Save button"),
        ("EXPORT_MODE_BTN", "Export Mode dropdown button"),
        ("EXPORT_MODE_FULL_OPTION", "Export Mode: Full song option"),
        ("EXPORT_START_BTN", "Export Start button"),
    ]
    for key, desc in steps:
        print(f"Capture {desc}")
        while True:
            if keyboard.is_pressed("space"):
                calibration[key] = pyautogui.position()
                print(f"  {key} = {calibration[key]}")
                time.sleep(0.5)
                break
            if keyboard.is_pressed("esc"):
                print("Calibration cancelled.")
                return False
    save_calibration()
    return True


def kill_fl():
    for p in psutil.process_iter(["name"]):
        if p.info["name"] == "FL64.exe":
            try:
                p.kill()
            except:
                pass
            time.sleep(0.5)


def find_fl_window():
    wins = []

    def cb(hwnd, arr):
        title = win32gui.GetWindowText(hwnd).lower()
        if win32gui.IsWindowVisible(hwnd) and "fl studio" in title:
            arr.append(hwnd)
        return True

    win32gui.EnumWindows(cb, wins)
    return wins[0] if wins else None


def extract_preset_name(ocr_text):
    # Look for pattern: number + colon + name
    match = re.search(r"\b\d+\s*:\s*(.+)", ocr_text)
    if match:
        # Return cleaned text
        name = match.group(1).strip()
        # Remove garbage characters
        name = re.sub(r"[^a-zA-Z0-9\s\-\_]", "", name)
        return name
    return None


def export_preset(preset_name):
    pyautogui.click(x=18, y=22)
    time.sleep(0.5)
    pyautogui.click(x=100, y=271)
    pyautogui.click(x=323, y=292)
    pyautogui.click(x=610, y=57)
    pyperclip.copy(OUTPUT_DIR)
    keyboard.press_and_release("ctrl+v")
    time.sleep(0.5)
    keyboard.press("enter")
    time.sleep(0.5)
    pyautogui.click(x=394, y=466)
    pyperclip.copy(preset_name)
    keyboard.press_and_release("ctrl+v")
    time.sleep(0.5)
    pyautogui.click(x=739, y=560)
    time.sleep(0.5)
    pyautogui.click(x=1175, y=863)
    time.sleep(10)


def render_preset(i):
    """
    Render C4, C5, C6 for a single preset_path,
    saving into out_folder.
    """

    kill_fl()
    subprocess.Popen(FL_PATH)

    hwnd = None
    for _ in range(15):
        hwnd = find_fl_window()
        if hwnd:
            break
        time.sleep(1)

    win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
    win32gui.SetForegroundWindow(hwnd)
    time.sleep(2.5)

    pyautogui.click(x=1251, y=83)
    time.sleep(0.5)
    pyautogui.click(x=911, y=612)
    time.sleep(0.5)
    pyautogui.click(x=1163, y=405)
    time.sleep(14)
    # Open Zenelogy
    pyautogui.click(x=808, y=479)
    time.sleep(0.5)
    # preset selection
    first_preset_y = 446
    pyautogui.doubleClick(x=1302, y=first_preset_y + i * 18)
    time.sleep(0.5)
    # Extract Preset Name via OCR
    screenshot = pyautogui.screenshot(region=region)
    text = pytesseract.image_to_string(screenshot)
    preset_name = extract_preset_name(text)
    print("Preset name extracted:", preset_name)
    time.sleep(0.5)
    # pyautogui.click(x=743, y=486)
    time.sleep(0.5)
    pyautogui.click(x=1212, y=83)
    time.sleep(0.5)
    pyautogui.moveTo(x=1903, y=476, duration=0.2)
    pyautogui.mouseDown(button="left")
    pyautogui.moveTo(x=1911, y=534, duration=0.5)
    pyautogui.mouseUp(button="left")
    time.sleep(0.5)
    # C4 click and change Time
    pyautogui.click(x=576, y=794)
    time.sleep(0.5)
    pyautogui.doubleClick(x=576, y=794)
    time.sleep(0.5)
    pyautogui.moveTo(x=926, y=608)
    pyautogui.mouseDown(button="left")
    pyautogui.moveTo(x=926, y=494, duration=0.5)
    pyautogui.mouseUp(button="left")
    pyautogui.moveTo(x=951, y=609)
    pyautogui.mouseDown(button="left")
    pyautogui.moveTo(x=951, y=627, duration=0.5)
    pyautogui.mouseUp(button="left")
    pyautogui.click(x=1098, y=669)
    time.sleep(0.5)
    pyautogui.click(x=576, y=794)
    time.sleep(0.5)
    pyautogui.click(x=570, y=532)
    time.sleep(0.5)
    pyautogui.click(x=572, y=266)
    time.sleep(0.5)
    pyautogui.click(x=773, y=116)
    time.sleep(0.5)
    pyautogui.click(x=592, y=265)
    time.sleep(0.5)
    pyautogui.click(x=587, y=531)
    time.sleep(0.5)
    pyautogui.click(x=619, y=26)
    pyautogui.mouseDown(button="left")
    pyautogui.moveTo(x=627, y=973, duration=0.5)
    pyautogui.mouseUp(button="left")
    export_preset(preset_name + "_C4")
    pyautogui.click(x=758, y=796)
    time.sleep(0.5)
    pyautogui.click(x=660, y=531)
    export_preset(preset_name + "_C5")
    pyautogui.click(x=686, y=265)
    time.sleep(0.5)
    pyautogui.click(x=649, y=533)
    export_preset(preset_name + "_C6")

    # Close FL Studio
    # win32gui.SetForegroundWindow(hwnd)
    # keyboard.press_and_release("alt+f4")
    # time.sleep(0.5)
    # keyboard.press_and_release("n")
    return True


# Main entry
if __name__ == "__main__":
    calibration = default_calibration()
    print("1=Calibrate   2=Batch Render")
    choice = input("Mode? ").strip()

    if choice == "1":
        calibrate()

    else:

        # ASK USER FOR LOOP COUNT
        loop_count = input("How many renders to run? ").strip()

        try:
            loop_count = int(loop_count)
        except:
            print("Invalid number.")
            exit()

        print(f"Running automation {loop_count} times...")

        for i in range(loop_count):
            print(f"[RUN {i+1}/{loop_count}]")

            render_preset(i)
