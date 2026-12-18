import time
import unittest
from unittest import mock

from robot.running.bodyrunner import WhileLimit
from robot.running.model import While
from robot.variables import Variables


class TestDurationLimit(unittest.TestCase):

    def test_wall_clock_jump_does_not_exceed_limit(self):
        limit = WhileLimit.create(While("True", limit="30s"), Variables())
        with limit:
            pass
        jumped = time.time() + 31
        with mock.patch("time.time", return_value=jumped), limit:
            pass


if __name__ == "__main__":
    unittest.main()
