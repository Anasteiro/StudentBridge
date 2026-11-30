import cv2
import platform
import time

backends = {
    "Darwin": cv2.CAP_AVFOUNDATION,
    "Linux": cv2.CAP_V4L2,
}
preferred_backend = backends.get(platform.system(), cv2.CAP_ANY)
camera = cv2.VideoCapture(0, preferred_backend)

if not camera.isOpened() and preferred_backend != cv2.CAP_ANY:
    camera.release()
    print(
        f"{platform.system()} camera backend unavailable; "
        "trying the default OpenCV backend."
    )
    camera = cv2.VideoCapture(0, cv2.CAP_ANY)

if not camera.isOpened():
    print("Camera not available")
    exit()

print("Camera opened. Waiting for image...")

start = time.time()

while time.time() - start < 10:
    success, frame = camera.read()

    if success:
        cv2.imshow("Camera Test", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()