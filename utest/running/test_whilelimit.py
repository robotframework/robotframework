import time
import unittest
from unittest import mock

from robot.running.bodyrunner import LimitExceeded, WhileLimit
from robot.running.model import While
from robot.variables import Variables


class TestDurationLimit(unittest.TestCase):

    def test_message_uses_current_variable_when_time_runs_out(self):
        variables = Variables()
        variables["${state}"] = "initial"
        loop = While("True", limit="1s", on_limit_message="${state}")
        limit = WhileLimit.create(loop, variables)
        with mock.patch("time.monotonic", side_effect=[0, 0, 2]):
            with limit:
                variables["${state}"] = "updated"
            with self.assertRaisesRegex(LimitExceeded, "^updated$"), limit:
                pass

    def test_wall_clock_jump_does_not_exceed_limit(self):
        limit = WhileLimit.create(While("True", limit="30s"), Variables())
        with limit:
            pass
        jumped = time.time() + 31
        with mock.patch("time.time", return_value=jumped), limit:
            pass


if __name__ == "__main__":
    unittest.main()
