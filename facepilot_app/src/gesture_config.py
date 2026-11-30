"""Supported FacePilot gesture sources and validated action mappings."""

import copy
import math


GESTURE_LABELS = {
    "mouth_left": "Mouth pull left",
    "mouth_right": "Mouth pull right",
    "brow_raise": "Eyebrow raise",
    "jaw_open": "Mouth open",
    "left_wink": "Left wink",
    "right_wink": "Right wink",
    "both_eyes_closed": "Both eyes closed",
    "smile": "Smile",
}

ACTION_LABELS = {
    "move_left": "Move left",
    "move_right": "Move right",
    "move_up": "Move up",
    "move_down": "Move down",
    "left_click": "Left click",
    "right_click": "Right click",
    "double_click": "Double click",
    "keyboard_toggle": "Toggle virtual keyboard",
}

DIRECTION_ACTIONS = ("move_left", "move_right", "move_up", "move_down")
CLICK_ACTIONS = ("left_click", "right_click")
ASSIGNABLE_GESTURES = tuple(GESTURE_LABELS)

MAPPING_OPTIONS = {
    **{
        action: (*ASSIGNABLE_GESTURES, "")
        for action in DIRECTION_ACTIONS
    },
    **{action: (*ASSIGNABLE_GESTURES, "") for action in CLICK_ACTIONS},
    "double_click": ("both_eyes_closed", ""),
    "keyboard_toggle": (*ASSIGNABLE_GESTURES, ""),
}

GESTURE_THRESHOLD_KEYS = {
    "mouth_left": "mouth",
    "mouth_right": "mouth",
    "brow_raise": "brow",
    "jaw_open": "jaw",
    "left_wink": "eye",
    "right_wink": "eye",
    "both_eyes_closed": "eye",
    "smile": "smile",
}

DEFAULT_GESTURE_CONFIGURATION = {
    "mappings": {
        "move_left": "mouth_right",
        "move_right": "mouth_left",
        "move_up": "brow_raise",
        "move_down": "jaw_open",
        "left_click": "left_wink",
        "right_click": "right_wink",
        "double_click": "both_eyes_closed",
        "keyboard_toggle": "smile",
    },
    "thresholds": {
        "mouth": 0.35,
        "brow": 0.50,
        "jaw": 0.45,
        "eye": 0.55,
        "smile": 0.70,
    },
    "sensitivity_percent": 100,
    "direction_debounce_frames": 2,
    "minimum_wink_hold_ms": 0,
    "double_click_hold_ms": 500,
    "cooldown_ms": 800,
}


def normalize_gesture_configuration(configuration):
    if not isinstance(configuration, dict):
        raise ValueError("Gesture configuration must be an object.")

    normalized = copy.deepcopy(DEFAULT_GESTURE_CONFIGURATION)
    mappings = configuration.get("mappings", normalized["mappings"])
    if not isinstance(mappings, dict) or set(mappings) != set(MAPPING_OPTIONS):
        raise ValueError("Gesture mappings are incomplete or invalid.")

    for action, gesture in mappings.items():
        if gesture not in MAPPING_OPTIONS[action]:
            raise ValueError(f"Unsupported gesture for {ACTION_LABELS[action]}.")
        normalized["mappings"][action] = gesture

    assigned = [
        gesture
        for gesture in normalized["mappings"].values()
        if gesture
    ]
    if len(assigned) != len(set(assigned)):
        raise ValueError("A gesture cannot be assigned to more than one action.")

    thresholds = configuration.get("thresholds", normalized["thresholds"])
    if not isinstance(thresholds, dict) or set(thresholds) != set(normalized["thresholds"]):
        raise ValueError("Gesture thresholds are incomplete or invalid.")
    for name, value in thresholds.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"The {name} gesture threshold must be a number.")
        if not math.isfinite(value) or not 0.1 <= value <= 0.9:
            raise ValueError(f"The {name} gesture threshold must be 10–90%.")
        normalized["thresholds"][name] = float(value)

    for name, low, high in (
        ("sensitivity_percent", 60, 140),
        ("direction_debounce_frames", 1, 8),
        ("minimum_wink_hold_ms", 0, 400),
        ("double_click_hold_ms", 250, 1500),
        ("cooldown_ms", 200, 2000),
    ):
        value = configuration.get(name, normalized[name])
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name.replace('_', ' ').capitalize()} must be a number.")
        if not math.isfinite(value) or not low <= value <= high:
            raise ValueError(
                f"{name.replace('_', ' ').capitalize()} must be between {low} and {high}."
            )
        normalized[name] = int(round(value))

    return normalized
