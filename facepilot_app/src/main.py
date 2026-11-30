import cv2
import importlib
import time
import math
import platform
from pathlib import Path

import mediapipe as mp
import numpy as np
import pyautogui

IS_MACOS = platform.system() == "Darwin"

from mediapipe.tasks import python
from mediapipe.tasks.python import vision


def _draw_connections(image, landmarks, connections, color, thickness):
    """Draw landmark connections with OpenCV. Replaces mediapipe's drawing_utils, which only newer MediaPipe
    releases ship next to the Tasks API; those releases carry a Google analytics uploader (SPEC §10), so FacePilot
    pins MediaPipe 0.10.21 and draws the mesh itself."""
    height, width = image.shape[:2]
    n = len(landmarks)
    for connection in connections:
        a, b = connection.start, connection.end
        if a >= n or b >= n:
            continue
        pa = (int(landmarks[a].x * width), int(landmarks[a].y * height))
        pb = (int(landmarks[b].x * width), int(landmarks[b].y * height))
        cv2.line(image, pa, pb, color, thickness, cv2.LINE_AA)

from gesture_detector import GestureDetector
from virtual_keyboard import VirtualKeyboard


# Configuration
MODEL_PATH = str(Path(__file__).resolve().with_name("face_landmarker.task"))

MIN_SPEED = 40
MAX_SPEED = 700
ACCELERATION = 250
LEFT_MOVEMENT_MULTIPLIER = 1.15

SMOOTHING_TIME = 0.12
FPS_SMOOTHING_TIME = 0.3

KEY_REPEAT_DELAY = 0.28
KEY_REPEAT_INTERVAL = 0.20
KEY_REPEAT_MIN_INTERVAL = 0.07
KEY_REPEAT_ACCELERATION = 0.25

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
            Quartz = importlib.import_module("Quartz")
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
    """Open the built-in Mac camera, or the default camera on other platforms."""
    system = platform.system()
    if system == "Darwin":
        try:
            avfoundation = importlib.import_module("AVFoundation")
        except ImportError as error:
            print(f"[ERROR] Could not import AVFoundation: {error}")
            return cv2.VideoCapture()

        devices = [
            *avfoundation.AVCaptureDevice.devicesWithMediaType_(
                avfoundation.AVMediaTypeVideo
            ),
            *avfoundation.AVCaptureDevice.devicesWithMediaType_(
                avfoundation.AVMediaTypeMuxed
            ),
        ]
        # Match OpenCV 5's AVFoundation device ordering before using its index.
        devices.sort(key=lambda device: device.uniqueID())
        camera_index = next(
            (
                index
                for index, device in enumerate(devices)
                if device.deviceType()
                == avfoundation.AVCaptureDeviceTypeBuiltInWideAngleCamera
            ),
            None,
        )
        if camera_index is None:
            print("[ERROR] Could not find the built-in Mac camera.")
            return cv2.VideoCapture()

        selected_device = devices[camera_index]
        print(
            "[INFO] Opening built-in camera "
            f"{selected_device.localizedName()} (AVFoundation index {camera_index})."
        )
        camera = cv2.VideoCapture(camera_index, cv2.CAP_AVFOUNDATION)
        if not camera.isOpened():
            camera.release()
            print("[ERROR] Could not open the built-in Mac camera.")
            return cv2.VideoCapture()
        return camera

    backends = {
        "Linux": cv2.CAP_V4L2,
    }
    preferred_backend = backends.get(system, cv2.CAP_ANY)
    camera = cv2.VideoCapture(0, preferred_backend)

    if not camera.isOpened() and preferred_backend != cv2.CAP_ANY:
        camera.release()
        print(
            f"[WARNING] {platform.system()} camera backend unavailable; "
            "trying the default OpenCV backend."
        )
        camera = cv2.VideoCapture(0, cv2.CAP_ANY)

    return camera


def draw_face_mesh_demo(frame, landmarks):
    height, width = frame.shape[:2]
    mesh_layer = np.zeros_like(frame)
    _draw_connections(mesh_layer, landmarks, vision.FaceLandmarksConnections.FACE_LANDMARKS_TESSELATION, (255, 112, 42), 1)
    _draw_connections(mesh_layer, landmarks, vision.FaceLandmarksConnections.FACE_LANDMARKS_CONTOURS, (255, 235, 92), 2)
    iris_connections = (
        vision.FaceLandmarksConnections.FACE_LANDMARKS_LEFT_IRIS,
        vision.FaceLandmarksConnections.FACE_LANDMARKS_RIGHT_IRIS,
    )
    for connections in iris_connections:
        _draw_connections(mesh_layer, landmarks, connections, (220, 82, 255), 2)

    face_oval = vision.FaceLandmarksConnections.FACE_LANDMARKS_FACE_OVAL
    face_indexes = {
        index
        for connection in face_oval
        for index in (connection.start, connection.end)
    }
    face_points = [
        (
            min(max(int(landmarks[index].x * width), 0), width - 1),
            min(max(int(landmarks[index].y * height), 0), height - 1),
        )
        for index in face_indexes
    ]
    left = min(point[0] for point in face_points)
    right = max(point[0] for point in face_points)
    top = min(point[1] for point in face_points)
    bottom = max(point[1] for point in face_points)
    padding = max(4, int((right - left) * 0.06))
    left = max(0, left - padding)
    right = min(width - 1, right + padding)
    top = max(0, top - padding)
    bottom = min(height - 1, bottom + padding)
    corner_length = max(10, int(min(right - left, bottom - top) * 0.09))
    bracket_color = (255, 235, 130)
    for x, y, horizontal, vertical in (
        (left, top, 1, 1),
        (right, top, -1, 1),
        (left, bottom, 1, -1),
        (right, bottom, -1, -1),
    ):
        cv2.line(
            mesh_layer,
            (x, y),
            (x + horizontal * corner_length, y),
            bracket_color,
            2,
            cv2.LINE_AA,
        )
        cv2.line(
            mesh_layer,
            (x, y),
            (x, y + vertical * corner_length),
            bracket_color,
            2,
            cv2.LINE_AA,
        )

    scan_phase = (math.sin(time.monotonic() * 1.4) + 1) / 2
    scan_y = top + int((bottom - top) * scan_phase)
    cv2.line(
        mesh_layer,
        (left + 2, scan_y),
        (right - 2, scan_y),
        (255, 255, 220),
        1,
        cv2.LINE_AA,
    )

    glow = cv2.GaussianBlur(mesh_layer, (0, 0), sigmaX=4)
    cv2.addWeighted(frame, 1.0, glow, 0.38, 0, dst=frame)
    cv2.addWeighted(frame, 1.0, mesh_layer, 0.82, 0, dst=frame)

def draw_face_mesh(frame, landmarks):
    _draw_connections(frame, landmarks, vision.FaceLandmarksConnections.FACE_LANDMARKS_TESSELATION, (192, 192, 192), 1)

    _draw_connections(frame, landmarks, vision.FaceLandmarksConnections.FACE_LANDMARKS_CONTOURS, (230, 230, 230), 2)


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
    virtual_keyboard = VirtualKeyboard()
    from gesture_settings import GestureConfigurationStore

    gesture_settings = GestureConfigurationStore()
    if gesture_settings.load_error:
        print(f"[ERROR] {gesture_settings.load_error}")
    gesture_detector = GestureDetector(
        gesture_settings.current_configuration
    )
    keyboard_navigation_ready = False
    keyboard_repeat_direction = None
    keyboard_repeat_started = 0.0
    keyboard_repeat_next = 0.0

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
    if gesture_detector.action_by_gesture.get("both_eyes_closed") == "double_click":
        print(
            "[INFO] Hold both eyes closed for "
            f"{gesture_detector.double_click_hold:.2f}s to double-click."
        )
    print("[INFO] Show the virtual keyboard with the HUD button.")
    if gesture_detector.action_by_gesture.get("smile") == "keyboard_toggle":
        print("[INFO] Smile to show or hide the virtual keyboard.")

    start_time = time.monotonic()
    last_cursor_update = start_time

    current_direction = "CENTER"
    direction_start = None

    current_speed = 0.0

    # Fractional movement accumulator
    move_x = 0.0
    move_y = 0.0

    last_event = "None"
    fps = 0.0

    left_eye = 0.0
    right_eye = 0.0
    eye_state = "OPEN"

    try:
        cv2.namedWindow("FacePilot", cv2.WINDOW_AUTOSIZE)
        cv2.setMouseCallback("FacePilot", virtual_keyboard.handle_main_mouse)
        virtual_keyboard.open()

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
            keyboard_face_mode = (
                virtual_keyboard.visible
                and not virtual_keyboard.minimized
                and virtual_keyboard.mode == "face"
            )
            keyboard_mode = (
                virtual_keyboard.visible
                and not virtual_keyboard.minimized
                and virtual_keyboard.mode == "keyboard"
            )
            face_mode = (
                keyboard_face_mode
                or not virtual_keyboard.visible
                or virtual_keyboard.minimized
            )

            # Face detection
            if result.face_landmarks:
                landmarks = result.face_landmarks[0]

                draw_face_mesh(frame, landmarks)

                # Extract blendshapes
                blendshapes = {
                    category.category_name: category.score
                    for category in result.face_blendshapes[0]
                }

                if face_mode or keyboard_mode:
                    face_direction, events = gesture_detector.update(blendshapes)
                    direction = face_direction if face_mode else "CENTER"
                else:
                    gesture_detector.reset()
                    direction = "CENTER"
                if keyboard_mode:
                    if (
                        gesture_detector.eye_state != "OPEN"
                        or virtual_keyboard.is_wink_backspace_held
                    ):
                        keyboard_navigation_ready = False
                        keyboard_repeat_direction = None
                    elif (
                        face_direction == "CENTER"
                        and gesture_detector.last_direction == "CENTER"
                        and gesture_detector.direction_frames >= gesture_detector.debounce_frames
                    ):
                        keyboard_navigation_ready = True
                        keyboard_repeat_direction = None
                    elif gesture_detector.last_direction != face_direction:
                        keyboard_repeat_direction = None
                    elif face_direction != "CENTER":
                        navigation_time = timestamp / 1000
                        if keyboard_navigation_ready:
                            virtual_keyboard.move_selection(face_direction.lower())
                            keyboard_navigation_ready = False
                            keyboard_repeat_direction = face_direction
                            keyboard_repeat_started = navigation_time
                            keyboard_repeat_next = navigation_time + KEY_REPEAT_DELAY
                            last_event = f"Keyboard: {face_direction.lower()}"
                        elif (
                            face_direction == keyboard_repeat_direction
                            and navigation_time >= keyboard_repeat_next
                        ):
                            virtual_keyboard.move_selection(face_direction.lower())
                            held_time = navigation_time - keyboard_repeat_started
                            interval = max(
                                KEY_REPEAT_MIN_INTERVAL,
                                KEY_REPEAT_INTERVAL
                                - KEY_REPEAT_ACCELERATION * (held_time - KEY_REPEAT_DELAY)
                            )
                            keyboard_repeat_next = navigation_time + interval
                            last_event = f"Keyboard: {face_direction.lower()}"
                        elif face_direction != keyboard_repeat_direction:
                            keyboard_repeat_direction = None
                else:
                    keyboard_navigation_ready = False
                    keyboard_repeat_direction = None
                eye_state = gesture_detector.eye_state

                left_eye = blendshapes.get("eyeBlinkLeft", 0)
                right_eye = blendshapes.get("eyeBlinkRight", 0)

            else:
                gesture_detector.reset()
                keyboard_navigation_ready = False
                keyboard_repeat_direction = None
                left_eye = 0.0
                right_eye = 0.0
                eye_state = "OPEN"

            face_pointer_over_keyboard = (
                keyboard_face_mode
                and any(
                    event in ("LEFT CLICK", "RIGHT CLICK", "DOUBLE CLICK")
                    for event in events
                )
                and virtual_keyboard.is_pointer_over_window()
            )

            # Mouse events
            for event in events:
                if event == "SMILE":
                    last_event = virtual_keyboard.toggle_visibility()
                    keyboard_navigation_ready = False
                    keyboard_repeat_direction = None
                    break
                elif keyboard_mode:
                    if event in ("LEFT CLICK", "RIGHT CLICK", "DOUBLE CLICK"):
                        hold_source = (
                            eye_state
                            if event != "DOUBLE CLICK" and eye_state in ("LEFT_WINK", "RIGHT_WINK")
                            else None
                        )
                        last_event = virtual_keyboard.activate_selected_key(hold_source)
                elif event == "LEFT CLICK":
                    toggle_action = virtual_keyboard.toggle_from_face_pointer()
                    if toggle_action is not None:
                        last_event = toggle_action
                    elif keyboard_face_mode and face_pointer_over_keyboard:
                        continue
                    else:
                        keyboard_action = (
                            None
                            if keyboard_face_mode
                            else virtual_keyboard.activate_hovered_key(
                                eye_state if eye_state == "LEFT_WINK" else None
                            )
                        )
                        if keyboard_action is None:
                            print("[EVENT] LEFT CLICK triggered")
                            pyautogui.click(button="left")
                            last_event = event
                        else:
                            print(f"[KEYBOARD] {keyboard_action}")
                            last_event = keyboard_action

                elif event == "RIGHT CLICK":
                    if keyboard_face_mode and face_pointer_over_keyboard:
                        continue
                    if not keyboard_face_mode and virtual_keyboard.is_pointer_over_window():
                        last_event = "Keyboard: use left wink"
                    else:
                        print("[EVENT] RIGHT CLICK triggered")
                        pyautogui.click(button="right")
                        last_event = event

                elif event == "DOUBLE CLICK":
                    toggle_action = virtual_keyboard.toggle_from_face_pointer()
                    if toggle_action is not None:
                        last_event = toggle_action
                    elif keyboard_face_mode and face_pointer_over_keyboard:
                        continue
                    else:
                        keyboard_action = (
                            None
                            if keyboard_face_mode
                            else virtual_keyboard.activate_hovered_key()
                        )
                        if keyboard_action is None:
                            print("[EVENT] DOUBLE CLICK EXECUTING")
                            execute_double_click()
                            last_event = event
                        else:
                            print(f"[KEYBOARD] {keyboard_action}")
                            last_event = keyboard_action

            # Cursor movement timing
            now = time.monotonic()
            frame_dt = now - last_cursor_update
            movement_dt = min(frame_dt, 0.05)
            last_cursor_update = now

            if face_mode:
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
            else:
                current_direction = "CENTER"
                direction_start = None
                current_speed = 0.0
                move_x = 0.0
                move_y = 0.0
                target_speed = 0.0

            # Time-based speed smoothing
            alpha = 1 - math.exp(-movement_dt / SMOOTHING_TIME)

            current_speed += (
                target_speed - current_speed
            ) * alpha

            # Calculate cursor movement
            dx = 0.0
            dy = 0.0

            if current_direction == "LEFT":
                dx = (
                    -current_speed
                    * movement_dt
                    * LEFT_MOVEMENT_MULTIPLIER
                )

            elif current_direction == "RIGHT":
                dx = current_speed * movement_dt

            elif current_direction == "UP":
                dy = -current_speed * movement_dt

            elif current_direction == "DOWN":
                dy = current_speed * movement_dt

            # Preserve fractional pixels
            move_x += dx
            move_y += dy

            pixel_x = int(move_x)
            pixel_y = int(move_y)

            move_x -= pixel_x
            move_y -= pixel_y

            if (
                face_mode
                and (pixel_x != 0 or pixel_y != 0)
            ):
                pyautogui.moveRel(pixel_x, pixel_y, duration=0)

            # Smooth the displayed FPS using the uncapped frame interval.
            instant_fps = 1 / max(frame_dt, 0.001)
            if fps == 0.0:
                fps = instant_fps
            else:
                fps_alpha = 1 - math.exp(-frame_dt / FPS_SMOOTHING_TIME)
                fps += (instant_fps - fps) * fps_alpha

            # HUD
            now = time.monotonic()
            if face_mode:
                display_direction = direction
            elif keyboard_mode and keyboard_repeat_direction:
                display_direction = "GESTURES: HOLD TO REPEAT"
            elif keyboard_mode and not keyboard_navigation_ready:
                display_direction = "GESTURES: RETURN TO NEUTRAL"
            else:
                display_direction = virtual_keyboard.mode.upper()
            draw_hud(
                frame,
                display_direction,
                current_speed,
                left_eye,
                right_eye,
                eye_state,
                now,
                last_event,
                fps,
                gesture_detector
            )

            virtual_keyboard.draw_main_toggle(frame)
            cv2.imshow("FacePilot", frame)
            virtual_keyboard.poll_x11_events()
            virtual_keyboard.update_backspace_hold(
                eye_state, bool(result.face_landmarks), left_eye, right_eye
            )
            virtual_keyboard.show()

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except pyautogui.FailSafeException:
        print("FacePilot stopped by mouse failsafe.")

    except KeyboardInterrupt:
        print("FacePilot interrupted.")

    finally:
        virtual_keyboard.close()
        camera.release()
        detector.close()
        cv2.destroyAllWindows()

        print("FacePilot stopped.")


def self_test():
    """FACEPILOT_SELFTEST=1: checks a built package without a camera or a window: the bundled model loads, a frame
    runs through the detector, the eye-tracking code and (if present) the system OCR load. Writes a short report to
    the file named by FACEPILOT_SELFTEST_OUT (or stdout) and returns 0 when everything needed works."""
    import os
    import sys

    lines, ok = [], True
    try:
        options = vision.FaceLandmarkerOptions(
            base_options=python.BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=vision.RunningMode.IMAGE, num_faces=1,
            output_face_blendshapes=True, output_facial_transformation_matrixes=True,
        )
        with vision.FaceLandmarker.create_from_options(options) as detector:
            blank = np.zeros((480, 640, 3), dtype=np.uint8)
            result = detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=blank))
        lines.append(f"model: ok ({Path(MODEL_PATH).name}), faces on a blank frame: {len(result.face_landmarks)}")
    except Exception as error:  # noqa: BLE001
        ok = False
        lines.append(f"model: FAILED {error}")
    try:
        import eye_gaze
        m = eye_gaze.GazeModel()
        lines.append(f"eye tracking: ok (calibrated={m.fitted})")
    except Exception as error:  # noqa: BLE001
        ok = False
        lines.append(f"eye tracking: FAILED {error}")
    try:
        import ocr_targets
        lines.append("ocr: " + ("available" if ocr_targets.make_backend() is not None else "not available (optional)"))
    except Exception as error:  # noqa: BLE001
        lines.append(f"ocr: not available (optional): {error}")
    lines.append(f"mediapipe {mp.__version__} · python {sys.version.split()[0]} · {platform.system()} {platform.machine()}")
    lines.append("SELFTEST " + ("PASSED" if ok else "FAILED"))
    text = "\n".join(lines)
    out = os.environ.get("FACEPILOT_SELFTEST_OUT")
    if out:
        Path(out).write_text(text, encoding="utf-8")
    else:
        print(text)
    return 0 if ok else 1


if __name__ == "__main__":
    import os
    import sys

    if os.environ.get("FACEPILOT_SELFTEST") == "1":
        sys.exit(self_test())

    from desktop_app import launch

    launch()