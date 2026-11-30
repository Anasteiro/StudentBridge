// Exact port of facepilot/legacy/src/gesture_detector.py (the team's original desktop FacePilot).
// Kept unchanged on purpose so tests can prove the browser version starts from the same behaviour.
// Only difference: time is passed in (seconds) instead of read from time.monotonic(), so it can be tested.
export class LegacyDetector {
  constructor() {
    this.thresholds = { mouth: 0.35, brow: 0.50, jaw: 0.45, eye: 0.55, eye_open: 0.3 };
    this.cooldown = 0.8;
    this.debounce_frames = 2;
    this.direction = "CENTER";
    this.direction_frames = 0;
    this.last_direction = "CENTER";
    this.last_click = 0;
    this.last_wink = null;
    this.eye_state = "OPEN";
    this.both_eyes_start = null;
    this.double_click_triggered = false;
    this.double_click_cooldown_end = 0;
    this.double_click_hold = 0.5;
    this.temporal_tolerance = 0.08;
    this.min_wink_hold = 0.05;   // defined in the original but never used
  }

  update(blendshapes, now) {
    const g = (n) => (blendshapes && blendshapes[n] !== undefined ? blendshapes[n] : 0);
    const mouthLeft = g("mouthLeft"), mouthRight = g("mouthRight");
    const brow = Math.max(g("browInnerUp"), (g("browOuterUpLeft") + g("browOuterUpRight")) / 2);
    let direction;
    if (mouthLeft > this.thresholds.mouth && mouthLeft > mouthRight) direction = "RIGHT";
    else if (mouthRight > this.thresholds.mouth && mouthRight > mouthLeft) direction = "LEFT";
    else if (brow > this.thresholds.brow) direction = "UP";
    else if (g("jawOpen") > this.thresholds.jaw) direction = "DOWN";
    else direction = "CENTER";

    if (direction === this.last_direction) this.direction_frames += 1;
    else { this.direction_frames = 1; this.last_direction = direction; }
    if (this.direction_frames >= this.debounce_frames) this.direction = direction;

    const lb = g("eyeBlinkLeft"), rb = g("eyeBlinkRight");
    const leftClosed = lb > this.thresholds.eye, rightClosed = rb > this.thresholds.eye;
    const bothClosed = leftClosed && rightClosed;
    const leftWink = leftClosed && rb < this.thresholds.eye_open;
    const rightWink = rightClosed && lb < this.thresholds.eye_open;
    const events = [];

    if (bothClosed) {
      if (this.both_eyes_start === null) { this.both_eyes_start = now; this.eye_state = "BOTH_CLOSED"; }
      const hold = now - this.both_eyes_start;
      if (hold >= this.double_click_hold && !this.double_click_triggered && now >= this.double_click_cooldown_end) {
        events.push("DOUBLE CLICK");
        this.double_click_triggered = true;
        this.double_click_cooldown_end = now + this.cooldown;
      }
      this.eye_state = this.double_click_triggered ? "DOUBLE_CLICK_READY" : "BOTH_CLOSED";
      this.last_wink = null;
    } else {
      if (this.both_eyes_start !== null) {
        const sinceExit = now - this.both_eyes_start - this.double_click_hold;
        if (sinceExit < this.temporal_tolerance) { /* keep state */ }
        else { this.both_eyes_start = null; this.double_click_triggered = false; }
      } else { this.both_eyes_start = null; this.double_click_triggered = false; }

      if (now >= this.double_click_cooldown_end) {
        const wink = leftWink ? "LEFT" : rightWink ? "RIGHT" : null;
        if (wink === null) { this.last_wink = null; this.eye_state = "OPEN"; }
        else if (wink !== this.last_wink && now - this.last_click >= this.cooldown) {
          events.push(wink === "LEFT" ? "LEFT CLICK" : "RIGHT CLICK");
          this.last_click = now; this.last_wink = wink; this.eye_state = `${wink}_WINK`;
        } else { this.eye_state = wink ? `${wink}_WINK` : "OPEN"; }
      } else { this.last_wink = null; this.eye_state = "OPEN"; }
    }
    return { direction: this.direction, events };
  }
}
