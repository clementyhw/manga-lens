import mss
from PIL import Image

def capture_screen_area(x, y, width, height):
    """
    Captures a specific region of the screen and returns a PIL Image.
    """
    with mss.mss() as sct:
        # define bounding box for mss
        monitor = {"top": y, "left": x, "width": width, "height": height}
        
        # Grab the screen data
        sct_img = sct.grab(monitor)
        
        # Convert raw bytes to a standard PIL Image
        img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
        return img