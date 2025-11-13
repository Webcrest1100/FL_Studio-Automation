import os
import re


PRESETS_DIR = r"D:\Missing Sounds\User\Correct\Correct FXP\Fx"

INVALID_CHARS = r''

for root, dirs, files in os.walk(PRESETS_DIR, topdown=False):

    for name in files:
        clean_name = re.sub(INVALID_CHARS, '', name)
        if name != clean_name:
            src = os.path.join(root, name)
            dst = os.path.join(root, clean_name)
            os.rename(src, dst)
            print(f"[FILE] Renamed: {src} -> {dst}")

    for name in dirs:
        clean_name = re.sub(INVALID_CHARS, '', name)
        if name != clean_name:
            src = os.path.join(root, name)
            dst = os.path.join(root, clean_name)
            os.rename(src, dst)
            print(f"[DIR] Renamed: {src} -> {dst}")

print("\n✅ Done! All preset file & folder names are cleaned.")
