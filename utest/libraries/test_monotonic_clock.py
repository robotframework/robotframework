import subprocess
import sys
import time
import unittest
from unittest import mock

from robot.libraries.BuiltIn import BuiltIn
from robot.libraries.Process import Process
from robot.utils.asserts import assert_true


def jumping_wall_clock():
    real_time = time.time
    calls = {"count": 0}

    def jump():
        calls["count"] += 1
        return real_time() + (100 if calls["count"] > 1 else 0)

    return jump


class TestMonotonicClock(unittest.TestCase):

    def test_sleep_ignores_wall_clock_jump(self):
        start = time.monotonic()
        with mock.patch("time.time", jumping_wall_clock()):
            BuiltIn()._sleep_in_parts(0.3)
        assert_true(time.monotonic() - start >= 0.25)

    def test_process_wait_ignores_wall_clock_jump(self):
        process = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(0.4)"]
        )
        start = time.monotonic()
        with mock.patch("time.time", jumping_wall_clock()):
            stopped = Process()._process_is_stopped(process, timeout=5)
        assert_true(stopped)
        assert_true(time.monotonic() - start >= 0.3)


if __name__ == "__main__":
    unittest.main()
