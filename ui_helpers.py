import os
from PIL import Image, ImageTk

ASSETS_PATH = os.path.join(os.path.dirname(__file__), "assets")

MAP_BACKGROUNDS = {
    "Base": "tharsis.jpg",
    "Vastitas Borealis": "vastitas.jpg",
    "Amazonis Planitia": "amazonis.jpg",
    "Hellas Basin": "hellas.jpg",
    "Elysium": "elysium.jpg"
}


# -------------------------------------------------
# Background Setter
# -------------------------------------------------

def set_background(bg_label, map_name=None, image_path=None):
    """
    Updates an existing background label with a new image.

    Parameters:
        bg_label   -> tk.Label used as background container
        map_name   -> Name of map (uses MAP_BACKGROUNDS)
        image_path -> Direct file path override (optional)
    """

    parent = bg_label.master
    parent.update()

    # Resolve file path
    if image_path:
        path = image_path
    elif map_name:
        filename = MAP_BACKGROUNDS.get(map_name)
        if not filename:
            print(f"[Background] Unknown map: {map_name}")
            return
        path = os.path.join(ASSETS_PATH, filename)
    else:
        print("[Background] No image source provided")
        return

    # Safety check
    if not os.path.exists(path):
        print(f"[Background] File not found: {path}")
        return

    # Load + resize image dynamically
    image = Image.open(path)
    image = image.resize(
        (parent.winfo_width(), parent.winfo_height())
    )

    bg_photo = ImageTk.PhotoImage(image)

    # Apply to existing label
    bg_label.config(image=bg_photo)
    bg_label.image = bg_photo   # Prevent garbage collection
