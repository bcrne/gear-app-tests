import os
import sys

# --- Set paths ---
FCGEAR_PATH = r"C:\Program Files\FreeCAD 1.0\Mod\fcgear_loo"
FREECAD_BIN = r"C:\Program Files\FreeCAD 1.0\bin"
OUTPUT_DIR = r"C:\RDMotion\1_Web-platform\10_Flask_app_Gear_design\v1\tmp"

# --- Setup environment ---
sys.path.append(FCGEAR_PATH)
sys.path.append(FREECAD_BIN)
os.environ["PATH"] = FREECAD_BIN + os.pathsep + os.environ["PATH"]

# --- Imports ---
from fcgear.gears.involutegear import InvoluteGear
import FreeCAD as App
import Part
import numpy as np

# --- Create new document ---
doc = App.newDocument("GearPairDoc")

# --- Shared gear parameters ---
module = 2.0
pressure_angle = 20.0
helix_angle = 0.0
height = 10.0
backlash = 0.05
clearance = 0.1
axle_diameter = 8.0
root_fillet_ratio = 0.25
head_fillet = 0.1

# --- Create gear 1 (19 teeth) ---
gear1 = doc.addObject("Part::FeaturePython", "Gear19")
InvoluteGear(gear1)
gear1.num_teeth = 17
gear1.module = module
gear1.pressure_angle = pressure_angle
gear1.helix_angle = helix_angle
gear1.height = height
gear1.backlash = backlash
gear1.clearance = clearance
gear1.root_fillet = root_fillet_ratio * gear1.module.Value
gear1.head_fillet = head_fillet
gear1.axle_hole = True
gear1.axle_holesize = axle_diameter
gear1.shift = 0.15   # profile shift +0.15·m

# --- Create gear 2 (31 teeth) ---
gear2 = doc.addObject("Part::FeaturePython", "Gear31")
InvoluteGear(gear2)
gear2.num_teeth = 53
gear2.module = module
gear2.pressure_angle = pressure_angle
gear2.helix_angle = -helix_angle  # opposite helix for proper meshing
gear2.height = height
gear2.backlash = backlash
gear2.clearance = clearance
gear2.root_fillet = root_fillet_ratio * gear2.module.Value
gear2.head_fillet = head_fillet
gear2.axle_hole = True
gear2.axle_holesize = axle_diameter
gear2.shift = -0.15  # profile shift -0.15·m

# --- Calculate center distance ---
# a = m * (z1 + z2) / (2 * cos(helix))
beta_rad = np.deg2rad(helix_angle)
center_distance = module * (gear1.num_teeth + gear2.num_teeth) / (2 )

if gear1.num_teeth % 2 == 0:
    rotation_angle=360/(gear1.num_teeth*2)
else:
    rotation_angle=0

# --- Position gear2 relative to gear1 ---

rotation = App.Rotation(App.Vector(0, 0, 1), rotation_angle)
gear1.Placement = App.Placement(App.Vector(0, 0, 0), rotation)
gear2.Placement = App.Placement(App.Vector(-center_distance, 0, 0), App.Rotation(0, 0, 0))

# --- Recompute ---
doc.recompute()

# --- Export individual gears ---
step_gear1 = os.path.join(OUTPUT_DIR, "gear_19.step")
step_gear2 = os.path.join(OUTPUT_DIR, "gear_31.step")
Part.export([gear1], step_gear1)
Part.export([gear2], step_gear2)

# --- Export gear pair ---
step_pair = os.path.join(OUTPUT_DIR, "gear_pair.step")
Part.export([gear1, gear2], step_pair)

print("\n✅ Export complete:")
print(f" - Gear 1 (19t):  {step_gear1}")
print(f" - Gear 2 (31t):  {step_gear2}")
print(f" - Gear Pair:     {step_pair}")
