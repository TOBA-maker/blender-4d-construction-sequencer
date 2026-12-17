"""
4D construction sequencing for Blender.

Reads a schedule CSV (collection, start_day, duration_days, phase), then:
  - keyframes each collection's objects to appear on their start day
  - colour-codes objects by phase (viewport Object colour)
  - sets the timeline length from the schedule
  - updates a "DateLabel" text object with the calendar date as you scrub

Setup:
  1. Organise your model into collections named as in the CSV
     (e.g. Foundation, Columns, Slabs, Walls, Roof).
  2. Save the .blend, put schedule.csv next to it.
  3. Open this file in Blender's Text Editor and press Run Script.

Tested target: Blender 3.6+ / 4.x. Adjust the settings below.
"""

import bpy
import csv
import datetime

# ---------------- Settings ----------------
CSV_PATH = bpy.path.abspath("//schedule.csv")   # next to the .blend file
PROJECT_START = datetime.date(2027, 1, 4)       # calendar date of day 0
FRAMES_PER_DAY = 2
LABEL_NAME = "DateLabel"

PHASE_COLORS = {
    "substructure":   (0.55, 0.35, 0.20, 1.0),
    "superstructure": (0.60, 0.60, 0.65, 1.0),
    "envelope":       (0.25, 0.50, 0.80, 1.0),
    "roofing":        (0.80, 0.30, 0.25, 1.0),
    "finishes":       (0.35, 0.70, 0.45, 1.0),
}
DEFAULT_COLOR = (0.8, 0.8, 0.8, 1.0)
# ------------------------------------------


def load_schedule(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rows.append({
                "collection": r["collection"].strip(),
                "start_day": int(r["start_day"]),
                "duration_days": int(r["duration_days"]),
                "phase": r.get("phase", "").strip().lower(),
            })
    return rows


def day_to_frame(day):
    return 1 + day * FRAMES_PER_DAY


def clear_old_animation(obj):
    if obj.animation_data:
        obj.animation_data_clear()


def animate_appearance(obj, start_frame):
    """Hidden before start_frame, visible from start_frame onward."""
    for prop in ("hide_viewport", "hide_render"):
        setattr(obj, prop, True)
        obj.keyframe_insert(prop, frame=start_frame - 1)
        setattr(obj, prop, False)
        obj.keyframe_insert(prop, frame=start_frame)


def show_object_colors():
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.shading.color_type = "OBJECT"


def ensure_label():
    obj = bpy.data.objects.get(LABEL_NAME)
    if obj is None:
        curve = bpy.data.curves.new(LABEL_NAME, type="FONT")
        obj = bpy.data.objects.new(LABEL_NAME, curve)
        bpy.context.scene.collection.objects.link(obj)
        obj.location = (0, 0, 0)
    return obj


def update_label(scene, depsgraph=None):
    obj = bpy.data.objects.get(LABEL_NAME)
    if obj is None:
        return
    day = (scene.frame_current - 1) // FRAMES_PER_DAY
    date = PROJECT_START + datetime.timedelta(days=max(day, 0))
    obj.data.body = f"{date.isoformat()}  (day {max(day, 0)})"


def register_handler():
    for h in list(bpy.app.handlers.frame_change_post):
        if getattr(h, "__name__", "") == "update_label":
            bpy.app.handlers.frame_change_post.remove(h)
    bpy.app.handlers.frame_change_post.append(update_label)


def run():
    scene = bpy.context.scene
    rows = load_schedule(CSV_PATH)
    last_frame = 1

    for row in rows:
        coll = bpy.data.collections.get(row["collection"])
        if coll is None:
            print(f"[4D] WARNING: collection '{row['collection']}' not found, skipped")
            continue

        start_f = day_to_frame(row["start_day"])
        end_f = day_to_frame(row["start_day"] + row["duration_days"])
        last_frame = max(last_frame, end_f)
        color = PHASE_COLORS.get(row["phase"], DEFAULT_COLOR)

        for obj in coll.all_objects:
            clear_old_animation(obj)
            obj.color = color
            animate_appearance(obj, start_f)

        print(f"[4D] {row['collection']}: frames {start_f}-{end_f}, phase={row['phase']}")

    scene.frame_start = 1
    scene.frame_end = last_frame
    ensure_label()
    register_handler()
    update_label(scene)
    show_object_colors()
    print(f"[4D] Done. Timeline set to 1-{last_frame}.")


run()
