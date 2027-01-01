import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from unittest import mock

from robot.libraries.OperatingSystem import OperatingSystem


class Clock:

    def __init__(self, jump, action=None):
        self.elapsed = 0
        self.jump = jump
        self.action = action

    def monotonic(self):
        return self.elapsed

    def time(self):
        return 1000 + self.elapsed + (self.jump if self.elapsed else 0)

    def sleep(self, seconds):
        self.elapsed += seconds
        if self.elapsed > 3:
            raise AssertionError("Wait exceeded the simulated time budget.")
        if self.action and self.elapsed >= 0.2:
            self.action()
            self.action = None


class TestOperatingSystemWaits(unittest.TestCase):

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "result.txt"
        self.library = OperatingSystem()

    def test_creation_before_timeout_with_forward_clock_jump(self):
        clock = Clock(100, self.path.touch)
        with mock.patch("robot.libraries.OperatingSystem.time", clock):
            self.library.wait_until_created(self.path, timedelta(seconds=1))
        self.assertTrue(self.path.exists())

    def test_removal_before_timeout_with_forward_clock_jump(self):
        self.path.touch()
        clock = Clock(100, self.path.unlink)
        with mock.patch("robot.libraries.OperatingSystem.time", clock):
            self.library.wait_until_removed(self.path, timedelta(seconds=1))
        self.assertFalse(self.path.exists())

    def test_creation_timeout_with_clock_jump(self):
        self._test_timeout(self.library.wait_until_created, "created")

    def test_removal_timeout_with_clock_jump(self):
        self.path.touch()
        self._test_timeout(self.library.wait_until_removed, "removed")

    def _test_timeout(self, wait, event):
        for jump in (100, -100):
            with self.subTest(jump=jump):
                clock = Clock(jump)
                with mock.patch("robot.libraries.OperatingSystem.time", clock):
                    with self.assertRaisesRegex(
                        AssertionError, f"was not {event} in 300 milliseconds"
                    ):
                        wait(self.path, timedelta(seconds=0.3))
                self.assertGreaterEqual(clock.elapsed, 0.3)
                self.assertLess(clock.elapsed, 0.5)

    def test_disabled_timeouts_with_clock_jump(self):
        for timeout in (None, timedelta(seconds=-1)):
            with self.subTest(timeout=timeout):
                clock = Clock(100, self.path.touch)
                with mock.patch("robot.libraries.OperatingSystem.time", clock):
                    self.library.wait_until_created(self.path, timeout)
                clock = Clock(100, self.path.unlink)
                with mock.patch("robot.libraries.OperatingSystem.time", clock):
                    self.library.wait_until_removed(self.path, timeout)


if __name__ == "__main__":
    unittest.main()
