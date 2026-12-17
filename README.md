# blender-4d-construction-sequencer
Blender Python script that animates a 4D construction sequence from a CSV schedule.
# Blender 4D Construction Sequencer

A Blender Python (bpy) script that animates a construction sequence from a CSV schedule.

## What it does
- Reads schedule.csv (collection, start_day, duration_days, phase)
- Makes each building collection appear on its start date
- Colour-codes objects by construction phase
- Sets the timeline length from the schedule
- Shows a live calendar date label as you scrub the timeline

## How to use
1. Organise your model into collections named as in schedule.csv.
2. Save your .blend file in the same folder as schedule.csv.
3. Open construction_4d_sequencer.py in Blender's Text Editor and click Run Script.

## Requirements
Blender 3.6 or newer.
