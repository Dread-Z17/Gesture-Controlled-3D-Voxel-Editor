from ursina import *
import threading
import gesture_events as ge
from hand_tracking import start_hand_tracking

# -----------------------------
# Start hand tracking thread
# -----------------------------
threading.Thread(target=start_hand_tracking, daemon=True).start()

app = Ursina()

# -----------------------------
# Visual style settings
# -----------------------------
VOXEL_COLOR = color.rgb(80, 220, 255)   # cyan hologram color
VOXEL_ALPHA = 0.35

current_pos = None

# -----------------------------
# Preview / ghost voxel
# -----------------------------
preview_voxel = Entity(
    model='cube',
    color=VOXEL_COLOR,
    alpha=0.25,
    scale=0.98,
    visible=False,
    double_sided=True
)

# -----------------------------
# Lighting (important for glass look)
# -----------------------------
DirectionalLight(y=2, z=3)
AmbientLight(color=color.rgba(255, 255, 255, 80))

# -----------------------------
# Ground plane
# -----------------------------
ground = Entity(
    model='plane',
    scale=20,
    texture='white_cube',
    texture_scale=(20, 20),
    collider='box'
)

# -----------------------------
# Voxel storage
# -----------------------------
voxel_positions = set()

# -----------------------------
# Utility: snap to grid
# -----------------------------
def snap(value, grid=1):
    return round(value / grid) * grid

# -----------------------------
# Convert hand → world position
# -----------------------------
def hand_to_world(x, y, d):
    world_x = (x - 0.5) * 10
    world_z = (0.5 - y) * 10

    # pinch distance controls height
    world_y = snap(6 - d * 25)

    return world_x, world_y, world_z

# -----------------------------
# Create hologram-style voxel
# -----------------------------
def create_voxel(pos):
    # inner translucent cube
    Entity(
        model='cube',
        color=VOXEL_COLOR,
        alpha=VOXEL_ALPHA,
        position=pos,
        scale=0.95,
        double_sided=True
    )

    # outer wireframe outline
    Entity(
        model='cube',
        color=color.white,
        alpha=0.15,
        position=pos,
        scale=1.0,
        wireframe=True
    )

# -----------------------------
# Main update loop
# -----------------------------
def update():
    global current_pos

    # Update preview voxel
    if ge.latest_index is not None:
        x, y = ge.latest_index
        d = ge.pinch_distance

        xw, yw, zw = hand_to_world(x, y, d)
        pos = (snap(xw), snap(yw), snap(zw))

        preview_voxel.position = pos
        preview_voxel.visible = True
        current_pos = pos

    # Place voxel on pinch release
    if ge.pinch_release and current_pos is not None:
        if current_pos not in voxel_positions:
            voxel_positions.add(current_pos)
            create_voxel(current_pos)

# -----------------------------
# Camera
# -----------------------------
EditorCamera()

# -----------------------------
# Run app
# -----------------------------
app.run()