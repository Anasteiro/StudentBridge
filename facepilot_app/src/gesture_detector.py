import time

from gesture_config import DEFAULT_GESTURE_CONFIGURATION, normalize_gesture_configuration


ACTION_EVENTS = {
    "left_click": "LEFT CLICK",
    "right_click": "RIGHT CLICK",
    "double_click": "DOUBLE CLICK",
    "keyboard_toggle": "SMILE",
}


class GestureDetector:
    def __init__(self, configuration=None):
        self.set_configuration(
            configuration or DEFAULT_GESTURE_CONFIGURATION,
            reset=False,
        )
        self.reset(await_neutral=False)

    def set_configuration(self, configuration, reset=True):
        configuration = normalize_gesture_configuration(configuration)
        self.configuration = configuration
        self.mappings = configuration["mappings"].copy()
        sensitivity = configuration["sensitivity_percent"] / 100
        self.thresholds = {
            name: value / sensitivity
            for name, value in configuration["thresholds"].items()
        }
        self.thresholds["eye_open"] = 0.3
        self.thresholds["smile_release"] = 0.4
        self.debounce_frames = configuration["direction_debounce_frames"]
        self.min_wink_hold = configuration["minimum_wink_hold_ms"] / 1000
        self.cooldown = configuration["cooldown_ms"] / 1000
        self.double_click_hold = (
            configuration["double_click_hold_ms"] / 1000
        )
        self.action_by_gesture = {
            gesture: action
            for action, gesture in self.mappings.items()
            if gesture
        }
        if reset:
            self.reset(await_neutral=True)

    def reset(self, await_neutral=True):
        """Clear gesture tracking state without changing detector configuration."""
        self.direction = "CENTER"
        self.direction_frames = 0
        self.last_direction = "CENTER"

        self.last_click = 0
        self.last_wink = None
        self.wink_started_at = None
        self.wink_triggered = False

        # Double-click detection state machine
        self.eye_state = "OPEN"  # OPEN, LEFT_WINK, RIGHT_WINK, BOTH_CLOSED, DOUBLE_CLICK_READY
        self.both_eyes_start = None
        self.double_click_triggered = False
        self.double_click_cooldown_end = 0
        self.smile_active = False
        self.active_gestures = ()
        self.gesture_scores = {}
        self.events_armed = not await_neutral

    def update(self, blendshapes):
        names = [
            "mouthLeft", "mouthRight", "jawOpen",
            "browInnerUp", "browOuterUpLeft",
            "browOuterUpRight", "eyeBlinkLeft",
            "eyeBlinkRight", "mouthSmileLeft", "mouthSmileRight"
        ]

        values = {
            name: blendshapes.get(name, 0)
            for name in names
        }

        mouth_left = values["mouthLeft"]
        mouth_right = values["mouthRight"]
        smile_score = (
            values["mouthSmileLeft"] + values["mouthSmileRight"]
        ) / 2
        smile_started = False
        if self.smile_active:
            if smile_score <= self.thresholds["smile_release"]:
                self.smile_active = False
        elif smile_score >= self.thresholds["smile"]:
            self.smile_active = True
            smile_started = True

        brow = max(
            values["browInnerUp"],
            (values["browOuterUpLeft"] + values["browOuterUpRight"]) / 2
        )
        previous_active = set(self.active_gestures)

        # Eye detection
        left_blink = values["eyeBlinkLeft"]
        right_blink = values["eyeBlinkRight"]

        # Determine raw eye closure states
        left_closed = left_blink > self.thresholds["eye"]
        right_closed = right_blink > self.thresholds["eye"]
        both_closed = left_closed and right_closed

        # Wink detection (one eye closed, other open)
        left_wink = left_closed and right_blink < self.thresholds["eye_open"]
        right_wink = right_closed and left_blink < self.thresholds["eye_open"]

        self.gesture_scores = {
            "mouth_left": mouth_left,
            "mouth_right": mouth_right,
            "brow_raise": brow,
            "jaw_open": values["jawOpen"],
            "left_wink": left_blink,
            "right_wink": right_blink,
            "both_eyes_closed": min(left_blink, right_blink),
            "smile": smile_score,
        }
        active = {
            "mouth_left": (
                mouth_left > self.thresholds["mouth"]
                and mouth_left > mouth_right
            ),
            "mouth_right": (
                mouth_right > self.thresholds["mouth"]
                and mouth_right > mouth_left
            ),
            "brow_raise": brow > self.thresholds["brow"],
            "jaw_open": values["jawOpen"] > self.thresholds["jaw"],
            "left_wink": left_wink,
            "right_wink": right_wink,
            "both_eyes_closed": both_closed,
            "smile": self.smile_active,
        }
        self.active_gestures = tuple(
            gesture for gesture, is_active in active.items() if is_active
        )

        events = []
        if self.events_armed:
            if smile_started:
                event = ACTION_EVENTS.get(
                    self.action_by_gesture.get("smile")
                )
                if event:
                    events.append(event)
            if not smile_started:
                for gesture in (
                    "mouth_left",
                    "mouth_right",
                    "brow_raise",
                    "jaw_open",
                ):
                    action = self.action_by_gesture.get(gesture)
                    event = ACTION_EVENTS.get(action)
                    if (
                        active[gesture]
                        and gesture not in previous_active
                        and event
                    ):
                        events.append(event)
        now = time.monotonic()

        # === DOUBLE-CLICK STATE MACHINE ===
        if both_closed:
            if self.both_eyes_start is None:
                # Entering both-eyes-closed state
                self.both_eyes_start = now
                self.eye_state = "BOTH_CLOSED"

            # Check if we've held both eyes closed long enough
            hold_time = now - self.both_eyes_start

            if (
                hold_time >= self.double_click_hold
                and not self.double_click_triggered
                and now >= self.double_click_cooldown_end
            ):
                event = (
                    ACTION_EVENTS.get(
                        self.action_by_gesture.get("both_eyes_closed")
                    )
                    if self.events_armed
                    else None
                )
                if event:
                    events.append(event)
                    self.double_click_cooldown_end = now + self.cooldown
                self.double_click_triggered = True

            self.eye_state = "DOUBLE_CLICK_READY" if self.double_click_triggered else "BOTH_CLOSED"
            self.last_wink = None
            self.wink_started_at = None
            self.wink_triggered = False

        else:
            self.both_eyes_start = None
            self.double_click_triggered = False

            # === WINK/SINGLE CLICK DETECTION ===
            # Only process winks if we're not in double-click detection cooldown
            if now >= self.double_click_cooldown_end:
                wink_gesture = (
                    "left_wink"
                    if left_wink
                    else "right_wink"
                    if right_wink
                    else None
                )

                if wink_gesture is None:
                    self.last_wink = None
                    self.wink_started_at = None
                    self.wink_triggered = False
                    self.eye_state = "OPEN"
                else:
                    if wink_gesture != self.last_wink:
                        self.last_wink = wink_gesture
                        self.wink_started_at = now
                        self.wink_triggered = False
                    if (
                        not self.wink_triggered
                        and now - self.wink_started_at >= self.min_wink_hold
                        and now - self.last_click >= self.cooldown
                    ):
                        action = self.action_by_gesture.get(wink_gesture)
                        event = ACTION_EVENTS.get(action)
                        if self.events_armed and event:
                            events.append(event)
                            self.last_click = now
                        self.wink_triggered = True
                    self.eye_state = (
                        "LEFT_WINK"
                        if wink_gesture == "left_wink"
                        else "RIGHT_WINK"
                    )
            else:
                # In double-click cooldown; ignore winks
                self.last_wink = None
                self.wink_started_at = None
                self.wink_triggered = False
                self.eye_state = "OPEN"

        direction_actions = {
            "move_left": "LEFT",
            "move_right": "RIGHT",
            "move_up": "UP",
            "move_down": "DOWN",
        }
        direction = "CENTER"
        smile_controls_keyboard = (
            self.action_by_gesture.get("smile") == "keyboard_toggle"
            and self.smile_active
        )
        if not smile_controls_keyboard:
            for gesture, is_active in active.items():
                action = self.action_by_gesture.get(gesture)
                if is_active and action in direction_actions:
                    direction = direction_actions[action]
                    break
        if direction == self.last_direction:
            self.direction_frames += 1
        else:
            self.direction_frames = 1
            self.last_direction = direction

        if self.direction_frames >= self.debounce_frames:
            self.direction = direction

        if not any(active.values()):
            self.events_armed = True

        return self.direction, events