import os
import shutil
import numpy as np
from scipy.io import wavfile

# === CONFIG ===
SOURCE_FOLDER = r"D:\Nexus Content\112\Textures and FX"
DEST_FOLDER = r"C:\Users\Usman\Desktop\Missing sounds"
SILENCE_THRESHOLD = 1e-4  # Adjust as needed

# Create base destination folder
os.makedirs(DEST_FOLDER, exist_ok=True)

for root, _, files in os.walk(SOURCE_FOLDER):
    for filename in files:
        if filename.lower().endswith(".wav"):
            filepath = os.path.join(root, filename)
            try:
                sample_rate, data = wavfile.read(filepath)

                # Stereo → Mono
                if len(data.shape) > 1:
                    data = np.mean(data, axis=1)

                max_val = np.max(np.abs(data))

                # Completely silent
                if max_val == 0:
                    print(f"[ZERO SOUND] {filepath}")
                    is_silent = True
                else:
                    data = data / max_val
                    is_silent = np.max(np.abs(data)) < SILENCE_THRESHOLD

                if is_silent:
                    # Create the relative path
                    relative_path = os.path.relpath(filepath, SOURCE_FOLDER)
                    dest_path = os.path.join(DEST_FOLDER, relative_path)
                    dest_dir = os.path.dirname(dest_path)

                    # Ensure target folder exists
                    os.makedirs(dest_dir, exist_ok=True)

                    # Move file
                    print(f"[SILENT] Moving to: {dest_path}")
                    shutil.move(filepath, dest_path)

            except Exception as e:
                print(f"[ERROR] {filepath}: {e}")
