"""macOS privacy permission checks used by the desktop application."""

from dataclasses import dataclass
import importlib
import platform
from typing import Callable


@dataclass(frozen=True)
class PermissionStatus:
    granted: bool
    label: str
    can_request: bool = False


def camera_permission_status():
    if platform.system() != "Darwin":
        return PermissionStatus(True, "Managed by the camera backend")

    try:
        avfoundation = importlib.import_module("AVFoundation")
    except ImportError as error:
        raise RuntimeError(f"AVFoundation is unavailable: {error}") from error

    status = avfoundation.AVCaptureDevice.authorizationStatusForMediaType_(
        avfoundation.AVMediaTypeVideo
    )
    if status == avfoundation.AVAuthorizationStatusAuthorized:
        return PermissionStatus(True, "Camera access granted")
    if status == avfoundation.AVAuthorizationStatusNotDetermined:
        return PermissionStatus(False, "Camera access not requested", True)
    if status == avfoundation.AVAuthorizationStatusDenied:
        return PermissionStatus(False, "Camera access denied")
    if status == avfoundation.AVAuthorizationStatusRestricted:
        return PermissionStatus(False, "Camera access restricted")
    return PermissionStatus(False, f"Unknown camera permission state: {status}")


def request_camera_permission(callback: Callable[[bool], None]):
    status = camera_permission_status()
    if status.granted or not status.can_request:
        callback(status.granted)
        return

    avfoundation = importlib.import_module("AVFoundation")
    avfoundation.AVCaptureDevice.requestAccessForMediaType_completionHandler_(
        avfoundation.AVMediaTypeVideo, callback
    )


def accessibility_permission_granted(prompt=False):
    if platform.system() != "Darwin":
        return True

    try:
        application_services = importlib.import_module("ApplicationServices")
    except ImportError as error:
        raise RuntimeError(
            f"ApplicationServices is unavailable: {error}"
        ) from error

    options = {application_services.kAXTrustedCheckOptionPrompt: bool(prompt)}
    return bool(application_services.AXIsProcessTrustedWithOptions(options))

