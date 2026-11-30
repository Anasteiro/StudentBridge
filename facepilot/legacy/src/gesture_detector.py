import time


class GestureDetector:
    def __init__(self):
        # Blendshape thresholds
        self.thresholds = {
            "mouth": 0.35,
            "brow": 0.50,
            "jaw": 0.45,
            "eye": 0.55,
            "eye_open": 0.3  # For detecting when eyes are open
        }

        self.cooldown = 0.8
        self.debounce_frames = 2

        self.direction = "CENTER"
        self.direction_frames = 0
        self.last_direction = "CENTER"

        self.last_click = 0
        self.last_wink = None

        # Double-click detection state machine
        self.eye_state = "OPEN"  # OPEN, LEFT_WINK, RIGHT_WINK, BOTH_CLOSED, DOUBLE_CLICK_READY
        self.both_eyes_start = None
        self.double_click_triggered = False
        self.double_click_cooldown_end = 0

        # Configuration for double-click
        self.double_click_hold = 0.5  # Time to hold both eyes closed (seconds)
        self.temporal_tolerance = 0.08  # Allow fluctuations within this window (seconds)
        self.min_wink_hold = 0.05  # Minimum time to hold wink to register (avoid accidental blinks)

    def update(self, blendshapes):
        names = [
            "mouthLeft", "mouthRight", "jawOpen",
            "browInnerUp", "browOuterUpLeft",
            "browOuterUpRight", "eyeBlinkLeft",
            "eyeBlinkRight"
        ]

        values = {
            name: blendshapes.get(name, 0)
            for name in names
        }

        mouth_left = values["mouthLeft"]
        mouth_right = values["mouthRight"]

        brow = max(
            values["browInnerUp"],
            (values["browOuterUpLeft"] + values["browOuterUpRight"]) / 2
        )

        # Direction detection
        if mouth_left > self.thresholds["mouth"] and mouth_left > mouth_right:
            direction = "RIGHT"

        elif mouth_right > self.thresholds["mouth"] and mouth_right > mouth_left:
            direction = "LEFT"

        elif brow > self.thresholds["brow"]:
            direction = "UP"

        elif values["jawOpen"] > self.thresholds["jaw"]:
            direction = "DOWN"

        else:
            direction = "CENTER"

        # Direction debouncing
        if direction == self.last_direction:
            self.direction_frames += 1
        else:
            self.direction_frames = 1
            self.last_direction = direction

        if self.direction_frames >= self.debounce_frames:
            self.direction = direction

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

        events = []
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
                events.append("DOUBLE CLICK")
                self.double_click_triggered = True
                self.double_click_cooldown_end = now + self.cooldown
                print(f"[{now:.2f}] DOUBLE CLICK detected (held for {hold_time:.2f}s)")

            self.eye_state = "DOUBLE_CLICK_READY" if self.double_click_triggered else "BOTH_CLOSED"
            self.last_wink = None

        else:
            # Eyes are not both closed
            if self.both_eyes_start is not None:
                # We were in both-closed state and just exited
                # Allow temporal tolerance to handle slight fluctuations
                time_since_exit = now - self.both_eyes_start - self.double_click_hold

                if time_since_exit < self.temporal_tolerance:
                    # Within temporal tolerance; keep state machine active for a bit
                    pass
                else:
                    # Exited and beyond tolerance; reset double-click detection
                    self.both_eyes_start = None
                    self.double_click_triggered = False
            else:
                # Was never in both-closed state; reset
                self.both_eyes_start = None
                self.double_click_triggered = False

            # === WINK/SINGLE CLICK DETECTION ===
            # Only process winks if we're not in double-click detection cooldown
            if now >= self.double_click_cooldown_end:
                wink = "LEFT" if left_wink else "RIGHT" if right_wink else None

                if wink is None:
                    self.last_wink = None
                    self.eye_state = "OPEN"

                elif wink != self.last_wink and now - self.last_click >= self.cooldown:
                    # New wink detected
                    events.append("LEFT CLICK" if wink == "LEFT" else "RIGHT CLICK")
                    self.last_click = now
                    self.last_wink = wink
                    self.eye_state = f"{wink}_WINK"
                else:
                    # Continuing existing wink or in cooldown
                    self.eye_state = f"{wink}_WINK" if wink else "OPEN"
            else:
                # In double-click cooldown; ignore winks
                self.last_wink = None
                self.eye_state = "OPEN"

        return self.direction, events