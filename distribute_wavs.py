import os
import shutil

PRESETS_DIR = r"D:\One-Shot Project\Xfer.Records.Serum.v1.363-TCD\Presets"
OUTPUT_DIR  = r"D:\ONE-SHOT-PROJECT\Output"
PRESET_EXTS = (".fxp", ".nmsv", ".xps")

fxp_map = {}
for root, _, files in os.walk(PRESETS_DIR):

    rel_folder = os.path.relpath(root, PRESETS_DIR)
    for fn in files:
        name, ext = os.path.splitext(fn)
        if ext.lower() in PRESET_EXTS:
            fxp_map.setdefault(name, []).append(rel_folder)

for fn in os.listdir(OUTPUT_DIR):
    if not fn.lower().endswith(".wav"):
        continue

    base, _ = os.path.splitext(fn)
    parts = base.rsplit("_", 1)
    if len(parts) != 2:
        print(f"Skipping unexpected file name: {fn}")
        continue

    preset_name, note = parts
    candidates = fxp_map.get(preset_name)
    if not candidates:
        print(f"No matching preset folder for '{preset_name}', skipping {fn}")
        continue
    if len(candidates) > 1:
        print(f"Ambiguous folders for '{preset_name}': {candidates}, skipping {fn}")
        continue

    rel_folder = candidates[0]
    target_folder = os.path.join(OUTPUT_DIR, rel_folder)
    os.makedirs(target_folder, exist_ok=True)

    src = os.path.join(OUTPUT_DIR, fn)
    dst = os.path.join(target_folder, fn)
    print(f"Moving {fn} → {rel_folder}\\{fn}")
    shutil.copy2(src, dst)

print("All done!")
