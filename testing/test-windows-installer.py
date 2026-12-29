#!/usr/bin/env python
"""Regression checks for the Windows installer entry points."""

from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / "installer" / "voxtype.iss").read_text(encoding="utf-8")


def section(name):
    match = re.search(
        rf"(?ms)^\[{re.escape(name)}\]\n(.*?)(?=^\[|\Z)", SCRIPT
    )
    if match is None:
        raise AssertionError(f"missing [{name}] section")
    return match.group(1)


class WindowsInstallerTests(unittest.TestCase):
    def test_main_shortcut_launches_the_daemon(self):
        icons = section("Icons")
        self.assertIn(
            r'Name: "{group}\Voxtype"; Filename: "{app}\{#AppExeName}"; Parameters: "daemon"',
            icons,
        )

    def test_settings_shortcut_remains_separate(self):
        icons = section("Icons")
        settings = next(
            line for line in icons.splitlines()
            if '{group}\\Voxtype Settings' in line
        )
        self.assertIn('{#AppSettingsExeName}', settings)
        self.assertNotIn('Parameters: "daemon"', settings)

    def test_autostart_registers_the_daemon_by_default(self):
        tasks = section("Tasks")
        task = next(
            line for line in tasks.splitlines()
            if 'Name: "autostart"' in line
        )
        self.assertNotIn("Flags: unchecked", task)

        run = section("Run")
        self.assertTrue(
            any(
                '{#AppExeName}' in line
                and 'Parameters: "install"' in line
                and "Tasks: autostart" in line
                for line in run.splitlines()
            ),
            "the autostart task must run voxtype.exe install",
        )


if __name__ == "__main__":
    unittest.main()
