import sys
import json
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from PySide6.QtCore import QSettings

from accessibility_settings import AccessibilityProfileStore


class AccessibilityProfileStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.settings_path = str(Path(self.temp_dir.name) / "settings.ini")
        self.store = AccessibilityProfileStore(
            QSettings(self.settings_path, QSettings.Format.IniFormat)
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_profiles_and_preferences_persist_across_store_instances(self):
        self.assertIn("Dyslexia-friendly", self.store.profile_names)
        self.assertEqual(self.store.current_preferences["font_size"], 13)
        self.assertEqual(self.store.current_preferences["theme"], "dark")
        self.assertFalse(self.store.current_preferences["high_contrast"])
        self.assertEqual(
            self.store._profiles["Dyslexia-friendly"]["background_color"],
            "#FFF4DD",
        )
        self.assertNotEqual(
            self.store._profiles["ADHD-friendly"],
            self.store._profiles["Default"],
        )
        self.assertTrue(
            self.store._profiles["ADHD-friendly"]["focus_mode"]
        )
        self.assertEqual(
            self.store._profiles["ADHD-friendly"]["background_color"], ""
        )
        self.assertTrue(
            self.store._profiles["High contrast"]["high_contrast"]
        )
        self.assertEqual(
            self.store._profiles["High contrast"]["background_color"],
            "#FFFFFF",
        )
        self.assertEqual(
            self.store._profiles["High contrast"]["foreground_color"],
            "#101828",
        )
        self.store.select_profile("Dyslexia-friendly")
        self.store.update_current(
            {
                "font_size": 22,
                "letter_spacing": 3,
                "background_color": "#123456",
            }
        )

        reopened = AccessibilityProfileStore(
            QSettings(self.settings_path, QSettings.Format.IniFormat)
        )

        self.assertEqual(reopened.active_profile, "Dyslexia-friendly")
        self.assertEqual(reopened.current_preferences["font_size"], 22)
        self.assertEqual(reopened.current_preferences["letter_spacing"], 3)
        self.assertEqual(
            reopened.current_preferences["background_color"], "#123456"
        )
        self.assertEqual(
            reopened.current_preferences["density"], "comfortable"
        )

    def test_profiles_can_be_created_duplicated_renamed_and_deleted(self):
        self.store.select_profile("ADHD-friendly")
        self.store.update_current({"focus_mode": False})
        self.store.duplicate_current("Focus test")
        self.assertEqual(self.store.current_preferences["focus_mode"], False)

        self.store.rename_current("Custom focus")
        self.assertIn("Custom focus", self.store.profile_names)
        self.assertNotIn("Focus test", self.store.profile_names)

        self.store.create_profile("Fresh profile")
        self.assertEqual(self.store.current_preferences["font_size"], 13)
        self.store.delete_current()
        self.assertNotIn("Fresh profile", self.store.profile_names)

    def test_reset_only_changes_the_active_profile(self):
        self.store.select_profile("Dyslexia-friendly")
        self.store.update_current({"font_size": 24})
        self.store.reset_current()

        self.assertEqual(self.store.current_preferences["font_size"], 13)
        self.assertEqual(
            self.store._profiles["ADHD-friendly"]["focus_mode"], True
        )

    def test_invalid_values_and_deleting_the_last_profile_are_rejected(self):
        self.store.create_profile("Only profile")
        while len(self.store.profile_names) > 1:
            self.store.delete_current()

        self.assertEqual(len(self.store.profile_names), 1)
        with self.assertRaisesRegex(ValueError, "[Aa]t least one"):
            self.store.delete_current()
        with self.assertRaisesRegex(ValueError, "font_size"):
            self.store.update_current({"font_size": 100})
        with self.assertRaisesRegex(ValueError, "hex color"):
            self.store.update_current({"background_color": "purple"})

    def test_existing_unedited_presets_update_and_custom_font_size_is_migrated(self):
        legacy_default = {
            "font_size": 14,
            "font_family": "",
            "letter_spacing": 0,
            "word_spacing": 0,
            "theme": "dark",
            "foreground_color": "",
            "background_color": "",
            "high_contrast": False,
            "density": "comfortable",
            "increase_controls": False,
            "focus_mode": False,
        }
        legacy_profiles = {
            "Default": legacy_default,
            "Dyslexia-friendly": {
                **legacy_default,
                "font_size": 18,
                "letter_spacing": 2,
                "word_spacing": 3,
                "density": "spacious",
            },
            "ADHD-friendly": {
                **legacy_default,
                "font_size": 16,
                "increase_controls": True,
                "focus_mode": True,
            },
            "High contrast": {
                **legacy_default,
                "foreground_color": "#FFFFFF",
                "background_color": "#000000",
                "high_contrast": True,
                "increase_controls": True,
            },
            "My custom profile": {
                **legacy_default,
                "font_size": 18,
                "focus_mode": True,
            },
        }
        self.store.settings.setValue(
            "accessibility/profiles", json.dumps(legacy_profiles)
        )
        self.store.settings.setValue("accessibility/active_profile", "Default")
        self.store.settings.remove("accessibility/profile_version")
        self.store.settings.sync()

        migrated = AccessibilityProfileStore(
            QSettings(self.settings_path, QSettings.Format.IniFormat)
        )

        self.assertEqual(migrated.current_preferences["font_size"], 13)
        self.assertEqual(
            migrated._profiles["Dyslexia-friendly"]["font_size"], 18
        )
        self.assertEqual(
            migrated._profiles["High contrast"]["font_size"], 17
        )
        self.assertEqual(
            migrated._profiles["My custom profile"]["font_size"], 24
        )
        self.assertTrue(
            migrated._profiles["My custom profile"]["focus_mode"]
        )

    def test_version_three_profiles_adopt_the_new_default_design_selectively(self):
        version_three_profiles = {
            "Default": {
                **self.store._profiles["Default"],
                "theme": "dark",
            },
            "Dyslexia-friendly": {
                **self.store._profiles["Dyslexia-friendly"],
                "font_size": 22,
                "letter_spacing": 2,
                "word_spacing": 4,
                "density": "spacious",
                "increase_controls": True,
            },
            "ADHD-friendly": {
                **self.store._profiles["ADHD-friendly"],
                "font_size": 18,
                "foreground_color": "#172337",
                "background_color": "#EFF4FB",
            },
        }
        self.store.settings.setValue(
            "accessibility/profiles", json.dumps(version_three_profiles)
        )
        self.store.settings.setValue("accessibility/active_profile", "Default")
        self.store.settings.setValue("accessibility/profile_version", 3)
        self.store.settings.sync()

        migrated = AccessibilityProfileStore(
            QSettings(self.settings_path, QSettings.Format.IniFormat)
        )

        self.assertEqual(migrated._profiles["Default"]["theme"], "dark")
        self.assertEqual(
            migrated._profiles["Dyslexia-friendly"]["font_size"], 18
        )
        self.assertEqual(
            migrated._profiles["Dyslexia-friendly"]["letter_spacing"], 1
        )
        self.assertEqual(
            migrated._profiles["Dyslexia-friendly"]["density"],
            "comfortable",
        )
        self.assertEqual(migrated._profiles["ADHD-friendly"]["theme"], "dark")
        self.assertEqual(
            migrated._profiles["ADHD-friendly"]["font_size"], 18
        )
        self.assertEqual(
            migrated._profiles["ADHD-friendly"]["foreground_color"], ""
        )
        self.assertEqual(
            migrated._profiles["ADHD-friendly"]["background_color"], ""
        )

    def test_version_four_profiles_switch_default_and_adhd_to_dark(self):
        version_four_profiles = {
            "Default": {
                **self.store._profiles["Default"],
                "theme": "light",
            },
            "ADHD-friendly": {
                **self.store._profiles["ADHD-friendly"],
                "theme": "light",
                "font_size": 18,
            },
        }
        self.store.settings.setValue(
            "accessibility/profiles", json.dumps(version_four_profiles)
        )
        self.store.settings.setValue("accessibility/active_profile", "Default")
        self.store.settings.setValue("accessibility/profile_version", 4)
        self.store.settings.sync()

        migrated = AccessibilityProfileStore(
            QSettings(self.settings_path, QSettings.Format.IniFormat)
        )

        self.assertEqual(migrated._profiles["Default"]["theme"], "dark")
        self.assertEqual(migrated._profiles["ADHD-friendly"]["theme"], "dark")
        self.assertEqual(migrated._profiles["ADHD-friendly"]["font_size"], 18)

    def test_version_five_default_profile_does_not_keep_high_contrast_override(self):
        version_five_profiles = {
            **self.store._profiles,
            "Default": {
                **self.store._profiles["Default"],
                "font_size": 17,
                "theme": "dark",
                "high_contrast": True,
            },
        }
        self.store.settings.setValue(
            "accessibility/profiles", json.dumps(version_five_profiles)
        )
        self.store.settings.setValue("accessibility/active_profile", "Default")
        self.store.settings.setValue("accessibility/profile_version", 5)
        self.store.settings.sync()

        migrated = AccessibilityProfileStore(
            QSettings(self.settings_path, QSettings.Format.IniFormat)
        )

        self.assertEqual(migrated.current_preferences["theme"], "dark")
        self.assertFalse(migrated.current_preferences["high_contrast"])
        self.assertEqual(migrated.current_preferences["font_size"], 17)

    def test_version_two_high_contrast_theme_updates_but_keeps_custom_size(self):
        version_two_profiles = {
            "High contrast": {
                **self.store._profiles["High contrast"],
                "font_size": 20,
                "theme": "dark",
                "foreground_color": "#FFFFFF",
                "background_color": "#000000",
            },
            "Custom colors": {
                **self.store._profiles["High contrast"],
                "background_color": "#202020",
            },
        }
        self.store.settings.setValue(
            "accessibility/profiles", json.dumps(version_two_profiles)
        )
        self.store.settings.setValue("accessibility/active_profile", "High contrast")
        self.store.settings.setValue("accessibility/profile_version", 2)
        self.store.settings.sync()

        migrated = AccessibilityProfileStore(
            QSettings(self.settings_path, QSettings.Format.IniFormat)
        )

        self.assertEqual(
            migrated._profiles["High contrast"]["background_color"], "#FFFFFF"
        )
        self.assertEqual(
            migrated._profiles["High contrast"]["foreground_color"], "#101828"
        )
        self.assertEqual(
            migrated._profiles["High contrast"]["theme"], "light"
        )
        self.assertEqual(
            migrated._profiles["High contrast"]["font_size"], 20
        )
        self.assertEqual(
            migrated._profiles["Custom colors"]["background_color"], "#202020"
        )


if __name__ == "__main__":
    unittest.main()
