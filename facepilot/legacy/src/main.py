import cv2
import time
import math
import platform
from pathlib import Path

import mediapipe as mp
import pyautogui

IS_MACOS = platform.system() == "Darwin"
if IS_MACOS:
    import Quartz

from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.vision import drawing_utils, drawing_styles

from gesture_detector import GestureDetector


# Configuration
MODEL_PATH = str(Path(__file__).resolve().with_name("face_landmarker.task"))

MIN_SPEED = 40
MAX_SPEED = 700
ACCELERATION = 250

SMOOTHING_TIME = 0.12

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0


def execute_double_click():
    """Execute one OS-recognized double-click at the current pointer position."""
    try:
        position = pyautogui.position()
        print(
            f"[DOUBLE-CLICK] Executing at "
            f"({position.x}, {position.y})"
        )

        if IS_MACOS:
            point = (position.x, position.y)
            for click_state in (1, 2):
                mouse_down = Quartz.CGEventCreateMouseEvent(
                    None,
                    Quartz.kCGEventLeftMouseDown,
                    point,
                    Quartz.kCGMouseButtonLeft
                )
                Quartz.CGEventSetIntegerValueField(
                    mouse_down,
                    Quartz.kCGMouseEventClickState,
                    click_state
                )
                Quartz.CGEventPost(Quartz.kCGHIDEventTap, mouse_down)

                mouse_up = Quartz.CGEventCreateMouseEvent(
                    None,
                    Quartz.kCGEventLeftMouseUp,
                    point,
                    Quartz.kCGMouseButtonLeft
                )
                Quartz.CGEventSetIntegerValueField(
                    mouse_up,
                    Quartz.kCGMouseEventClickState,
                    click_state
                )
                Quartz.CGEventPost(Quartz.kCGHIDEventTap, mouse_up)

            print("[DOUBLE-CLICK] Executed via Quartz")
        else:
            pyautogui.doubleClick()
            print("[DOUBLE-CLICK] Executed via PyAutoGUI")
        return True

    except pyautogui.FailSafeException:
        print("[ERROR] Double-click cancelled by mouse failsafe.")
        return False
    except OSError as e:
        print(f"[ERROR] execute_double_click() exception: {e}")
        return False


def open_camera():
    """Open the default camera using the backend preferred by the current OS."""
    backends = {
        "Darwin": cv2.CAP_AVFOUNDATION,
        "Linux": cv2.CAP_V4L2,
    }
    preferred_backend = backends.get(platform.system(), cv2.CAP_ANY)
    camera = cv2.VideoCapture(0, preferred_backend)

    if not camera.isOpened() and preferred_backend != cv2.CAP_ANY:
        camera.release()
        print(
            f"[WARNING] {platform.system()} camera backend unavailable; "
            "trying the default OpenCV backend."
        )
        camera = cv2.VideoCapture(0, cv2.CAP_ANY)

    return camera


def draw_face_mesh(frame, landmarks):
    drawing_utils.draw_landmarks(
        image=frame,
        landmark_list=landmarks,
        connections=vision.FaceLandmarksConnections.FACE_LANDMARKS_TESSELATION,
        landmark_drawing_spec=None,
        connection_drawing_spec=drawing_styles.get_default_face_mesh_tesselation_style()
    )

    drawing_utils.draw_landmarks(
        image=frame,
        landmark_list=landmarks,
        connections=vision.FaceLandmarksConnections.FACE_LANDMARKS_CONTOURS,
        landmark_drawing_spec=None,
        connection_drawing_spec=drawing_styles.get_default_face_mesh_contours_style()
    )


def draw_hud(frame, direction, speed, left_eye, right_eye, eye_state, eye_state_time, last_event, fps, gesture_detector):
    cv2.putText(
        frame, f"Direction: {direction}",
        (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2
    )

    cv2.putText(
        frame, f"Speed: {int(speed)} px/s",
        (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2
    )

    cv2.putText(
        frame, f"Left Eye: {left_eye:.2f}",
        (20, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2
    )

    cv2.putText(
        frame, f"Right Eye: {right_eye:.2f}",
        (20, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2
    )

    # Eye gesture state with color coding
    state_color = (255, 255, 255)
    if eye_state == "BOTH_CLOSED":
        state_color = (0, 165, 255)  # Orange
    elif eye_state == "DOUBLE_CLICK_READY":
        state_color = (0, 255, 0)  # Green
    elif "WINK" in eye_state:
        state_color = (255, 0, 0)  # Red
    
    cv2.putText(
        frame, f"Eye State: {eye_state}",
        (20, 175), cv2.FONT_HERSHEY_SIMPLEX, 0.6, state_color, 2
    )

    # Time remaining for double-click (if applicable)
    if gesture_detector.both_eyes_start is not None:
        hold_time = eye_state_time - gesture_detector.both_eyes_start
        time_remaining = max(0, gesture_detector.double_click_hold - hold_time)
        progress_pct = min(100, (hold_time / gesture_detector.double_click_hold) * 100)
        
        cv2.putText(
            frame, f"Double-Click: {progress_pct:.0f}% ({time_remaining:.2f}s)",
            (20, 210), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 200, 255), 2
        )
    else:
        cv2.putText(
            frame, f"Double-Click: Ready",
            (20, 210), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 2
        )

    cv2.putText(
        frame, f"Last Event: {last_event}",
        (20, 245), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2
    )

    cv2.putText(
        frame, f"FPS: {fps:.1f}",
        (20, 280), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2
    )


def main():
    gesture_detector = GestureDetector()

    # MediaPipe setup
    options = vision.FaceLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=MODEL_PATH),
        running_mode=vision.RunningMode.VIDEO,
        num_faces=1,
        output_face_blendshapes=True,
        output_facial_transformation_matrixes=True
    )

    detector = vision.FaceLandmarker.create_from_options(options)

    # Camera setup
    camera = open_camera()

    if not camera.isOpened():
        print("Error: Could not open camera.")
        detector.close()
        return

    print("FacePilot started.")
    print("Press Q to quit.")
    print("[INFO] Double-click will execute when both eyes closed for 0.5s")

    start_time = time.monotonic()
    last_cursor_update = start_time

    current_direction = "CENTER"
    direction_start = None

    current_speed = 0.0

    # Fractional movement accumulator
    move_x = 0.0
    move_y = 0.0

    last_event = "None"

    left_eye = 0.0
    right_eye = 0.0
    eye_state = "OPEN"

    try:
        while True:
            success, frame = camera.read()

            if not success:
                print("Error: Could not read camera frame.")
                break

            # Mirror camera image
            frame = cv2.flip(frame, 1)

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb_frame
            )

            timestamp = int((time.monotonic() - start_time) * 1000)

            result = detector.detect_for_video(mp_image, timestamp)

            direction = "NO FACE"
            events = []

            # Face detection
            if result.face_landmarks:
                landmarks = result.face_landmarks[0]

                draw_face_mesh(frame, landmarks)

                # Extract blendshapes
                blendshapes = {
                    category.category_name: category.score
                    for category in result.face_blendshapes[0]
                }

                direction, events = gesture_detector.update(blendshapes)
                eye_state = gesture_detector.eye_state

                left_eye = blendshapes.get("eyeBlinkLeft", 0)
                right_eye = blendshapes.get("eyeBlinkRight", 0)

            else:
                left_eye = 0.0
                right_eye = 0.0
                eye_state = "OPEN"

            # Mouse events
            for event in events:
                if event == "LEFT CLICK":
                    print(f"[EVENT] LEFT CLICK triggered")
                    pyautogui.click(button="left")
                    last_event = event

                elif event == "RIGHT CLICK":
                    print(f"[EVENT] RIGHT CLICK triggered")
                    pyautogui.click(button="right")
                    last_event = event

                elif event == "DOUBLE CLICK":
                    print(f"[EVENT] ⭐ DOUBLE CLICK EXECUTING ⭐")
                    execute_double_click()
                    last_event = event

            # Cursor movement timing
            now = time.monotonic()
            dt = min(now - last_cursor_update, 0.05)
            last_cursor_update = now

            # Progressive acceleration
            if direction not in ("CENTER", "NO FACE"):
                if direction != current_direction:
                    current_direction = direction
                    direction_start = now

                held_time = now - direction_start

                target_speed = min(
                    MIN_SPEED + ACCELERATION * held_time,
                    MAX_SPEED
                )

            else:
                current_direction = "CENTER"
                direction_start = None
                target_speed = 0.0

            # Time-based speed smoothing
            alpha = 1 - math.exp(-dt / SMOOTHING_TIME)

            current_speed += (
                target_speed - current_speed
            ) * alpha

            # Calculate cursor movement
            dx = 0.0
            dy = 0.0

            if current_direction == "LEFT":
                dx = -current_speed * dt

            elif current_direction == "RIGHT":
                dx = current_speed * dt

            elif current_direction == "UP":
                dy = -current_speed * dt

            elif current_direction == "DOWN":
                dy = current_speed * dt

            # Preserve fractional pixels
            move_x += dx
            move_y += dy

            pixel_x = int(move_x)
            pixel_y = int(move_y)

            move_x -= pixel_x
            move_y -= pixel_y

            if pixel_x != 0 or pixel_y != 0:
                pyautogui.moveRel(pixel_x, pixel_y, duration=0)

            # FPS calculation
            fps = 1 / max(dt, 0.001)

            # HUD
            now = time.monotonic()
            draw_hud(
                frame,
                direction,
                current_speed,
                left_eye,
                right_eye,
                eye_state,
                now,
                last_event,
                fps,
                gesture_detector
            )

            cv2.imshow("FacePilot", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except pyautogui.FailSafeException:
        print("FacePilot stopped by mouse failsafe.")

    except KeyboardInterrupt:
        print("FacePilot interrupted.")

    finally:
        camera.release()
        detector.close()
        cv2.destroyAllWindows()

        print("FacePilot stopped.")


if __name__ == "__main__":
    main()