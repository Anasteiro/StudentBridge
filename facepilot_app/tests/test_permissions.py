import sys
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from permissions import (
    accessibility_permission_granted,
    camera_permission_status,
    request_camera_permission,
)


class PermissionTests(unittest.TestCase):
    def test_camera_permission_requests_access_only_when_undetermined(self):
        avfoundation = types.ModuleType("AVFoundation")
        avfoundation.AVMediaTypeVideo = "video"
        avfoundation.AVAuthorizationStatusAuthorized = 3
        avfoundation.AVAuthorizationStatusNotDetermined = 0
        avfoundation.AVAuthorizationStatusDenied = 2
        avfoundation.AVAuthorizationStatusRestricted = 1
        device = MagicMock()
        device.authorizationStatusForMediaType_.return_value = 0
        device.requestAccessForMediaType_completionHandler_.side_effect = (
            lambda media_type, callback: callback(True)
        )
        avfoundation.AVCaptureDevice = device
        callback = MagicMock()

        with (
            patch("permissions.platform.system", return_value="Darwin"),
            patch("permissions.importlib.import_module", return_value=avfoundation),
        ):
            status = camera_permission_status()
            request_camera_permission(callback)

        self.assertFalse(status.granted)
        self.assertTrue(status.can_request)
        callback.assert_called_once_with(True)
        device.requestAccessForMediaType_completionHandler_.assert_called_once()

    def test_camera_permission_does_not_prompt_after_denial(self):
        avfoundation = types.ModuleType("AVFoundation")
        avfoundation.AVMediaTypeVideo = "video"
        avfoundation.AVAuthorizationStatusAuthorized = 3
        avfoundation.AVAuthorizationStatusNotDetermined = 0
        avfoundation.AVAuthorizationStatusDenied = 2
        avfoundation.AVAuthorizationStatusRestricted = 1
        device = MagicMock()
        device.authorizationStatusForMediaType_.return_value = 2
        avfoundation.AVCaptureDevice = device
        callback = MagicMock()

        with (
            patch("permissions.platform.system", return_value="Darwin"),
            patch("permissions.importlib.import_module", return_value=avfoundation),
        ):
            status = camera_permission_status()
            request_camera_permission(callback)

        self.assertFalse(status.granted)
        self.assertFalse(status.can_request)
        callback.assert_called_once_with(False)
        device.requestAccessForMediaType_completionHandler_.assert_not_called()

    def test_accessibility_permission_uses_explicit_prompt_option(self):
        application_services = types.ModuleType("ApplicationServices")
        application_services.kAXTrustedCheckOptionPrompt = "prompt"
        application_services.AXIsProcessTrustedWithOptions = MagicMock(
            return_value=False
        )

        with (
            patch("permissions.platform.system", return_value="Darwin"),
            patch(
                "permissions.importlib.import_module",
                return_value=application_services,
            ),
        ):
            granted = accessibility_permission_granted(prompt=True)

        self.assertFalse(granted)
        application_services.AXIsProcessTrustedWithOptions.assert_called_once_with(
            {"prompt": True}
        )

    def test_permissions_are_not_required_by_this_flow_off_macos(self):
        with patch("permissions.platform.system", return_value="Linux"):
            self.assertTrue(camera_permission_status().granted)
            self.assertTrue(accessibility_permission_granted())

    def test_worker_blocks_system_clicks_without_accessibility_permission(self):
        from desktop_app import CameraWorker

        worker = CameraWorker(MagicMock(), input_allowed=False)
        with (
            patch("desktop_app.pyautogui.click") as click,
            patch("desktop_app.facepilot.execute_double_click") as double_click,
        ):
            for event in ("LEFT CLICK", "RIGHT CLICK", "DOUBLE CLICK"):
                result = worker._handle_events(
                    [event], "OPEN", False, False, "None"
                )
                self.assertIn("Accessibility permission required", result)

        click.assert_not_called()
        double_click.assert_not_called()


if __name__ == "__main__":
    unittest.main()
