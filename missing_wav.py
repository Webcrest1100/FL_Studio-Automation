import os
import shutil

# ── CONFIG ─────────────────────────────────────────────────────────────
# Root of your preset files (nested folders containing .fxp/.nmsv/.xps)
PRESETS_DIR = r"D:\One-Shot Project\Xfer.Records.Serum.v1.363-TCD\Presets"
# Flat folder where all your .wav exports currently sit
OUTPUT_DIR  = r"D:\ONE-SHOT-PROJECT\Output"
# Where to create the mirrored folder tree and copy into
MIRROR_DIR  = r"D:\Serum"
# Extensions of preset files to discover
PRESET_EXTS = (".fxp", ".nmsv", ".xps")
# ────────────────────────────────────────────────────────────────────────

# 1) Gather all presets: list of (basename, relative_folder)
preset_list = []
for root, _, files in os.walk(PRESETS_DIR):
    rel_folder = os.path.relpath(root, PRESETS_DIR)
    for fn in files:
        name, ext = os.path.splitext(fn)
        if ext.lower() in PRESET_EXTS:
            preset_list.append((name, rel_folder))

# 2) Create mirror of the folder structure
for _, rel in preset_list:
    os.makedirs(os.path.join(MIRROR_DIR, rel), exist_ok=True)
# Also a catch-all for files that don’t match any preset
unmatched_dir = os.path.join(MIRROR_DIR, "_unmatched")
os.makedirs(unmatched_dir, exist_ok=True)

# 3) Copy every WAV from OUTPUT_DIR into the correct mirrored folder
for fn in os.listdir(OUTPUT_DIR):
    if not fn.lower().endswith(".wav"):
        continue

    base, _ = os.path.splitext(fn)
    matches = []
    for preset_name, rel in preset_list:
        # case-insensitive prefix match
        if base.lower().startswith(preset_name.lower()):
            matches.append((preset_name, rel))

    if matches:
        # If multiple presets match, pick the one with the longest name (best fit)
        _, rel_folder = max(matches, key=lambda x: len(x[0]))
        dest = os.path.join(MIRROR_DIR, rel_folder)
    else:
        # no match → put into _unmatched
        dest = unmatched_dir

    src_path = os.path.join(OUTPUT_DIR, fn)
    dst_path = os.path.join(dest, fn)
    print(f"Copying {fn} → {os.path.relpath(dest, MIRROR_DIR)}")
    shutil.copy2(src_path, dst_path)

print("\nAll done! Your WAVs have been copied into the mirrored folder tree.")