"""
waste_categories.py - Gomi Bunseki: one shared waste-category table.
Used by detect_led.py and detect_led_measure.py, so both always agree.

Maps the COCO class names that YOLOv8 knows to 3 waste categories,
based on typical Tokyo household rules. Rules differ by city/ward:
edit this table to match yours.

  COMBUSTIBLE     (燃やすごみ)      -> letter C -> red LED
  NON-COMBUSTIBLE (燃やさないごみ)  -> letter U -> green LED
  RECYCLABLE      (資源)            -> letter R -> yellow LED

COCO classes NOT listed here are ignored on purpose:
people, animals, vehicles, and large furniture/appliances
(粗大ごみ / special recycling, too big for a robot arm).
"""

CATEGORY = {
    # ---- COMBUSTIBLE (燃やすごみ): food, cloth/leather, soft plastic, toys ----
    "banana": "COMBUSTIBLE",
    "apple": "COMBUSTIBLE",
    "orange": "COMBUSTIBLE",
    "broccoli": "COMBUSTIBLE",
    "carrot": "COMBUSTIBLE",
    "sandwich": "COMBUSTIBLE",
    "hot dog": "COMBUSTIBLE",
    "pizza": "COMBUSTIBLE",
    "donut": "COMBUSTIBLE",
    "cake": "COMBUSTIBLE",
    "tie": "COMBUSTIBLE",
    "teddy bear": "COMBUSTIBLE",
    "handbag": "COMBUSTIBLE",
    "baseball glove": "COMBUSTIBLE",
    "sports ball": "COMBUSTIBLE",
    "frisbee": "COMBUSTIBLE",
    "kite": "COMBUSTIBLE",
    "toothbrush": "COMBUSTIBLE",

    # ---- NON-COMBUSTIBLE (燃やさないごみ): metal, ceramic, glassware, small electronics ----
    "wine glass": "NON-COMBUSTIBLE",
    "cup": "NON-COMBUSTIBLE",        # COCO "cup" is usually a mug (ceramic)
    "bowl": "NON-COMBUSTIBLE",
    "vase": "NON-COMBUSTIBLE",
    "fork": "NON-COMBUSTIBLE",
    "knife": "NON-COMBUSTIBLE",
    "spoon": "NON-COMBUSTIBLE",
    "scissors": "NON-COMBUSTIBLE",
    "umbrella": "NON-COMBUSTIBLE",
    "clock": "NON-COMBUSTIBLE",
    "cell phone": "NON-COMBUSTIBLE",  # many wards collect phones as 小型家電
    "remote": "NON-COMBUSTIBLE",
    "mouse": "NON-COMBUSTIBLE",
    "keyboard": "NON-COMBUSTIBLE",
    "hair drier": "NON-COMBUSTIBLE",

    # ---- RECYCLABLE (資源): bottles, paper ----
    "bottle": "RECYCLABLE",           # PET / glass bottles -> 資源
    "book": "RECYCLABLE",             # paper, magazines, cardboard boxes -> 資源
}

# Letter sent to the Arduino for each category
LETTER = {"COMBUSTIBLE": "C", "NON-COMBUSTIBLE": "U", "RECYCLABLE": "R"}

# Box colour on screen (OpenCV uses BGR order)
COLOR = {
    "COMBUSTIBLE": (0, 0, 255),        # red
    "NON-COMBUSTIBLE": (0, 200, 0),    # green
    "RECYCLABLE": (0, 220, 255),       # yellow
}


def decide(found):
    """found = set of categories seen in this frame.
    Returns one letter:
      C / U / R = exactly one category in view
      B         = more than one category in view (mixed - remove items)
      N         = nothing in view
    """
    if len(found) == 0:
        return "N"
    if len(found) > 1:
        return "B"
    return LETTER[next(iter(found))]
