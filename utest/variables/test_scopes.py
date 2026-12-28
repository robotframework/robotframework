import gc
import platform
import unittest
import weakref

from robot.conf import RobotSettings
from robot.variables.scopes import VariableScopes


class TestVariableScopes(unittest.TestCase):

    @unittest.skipUnless(platform.python_implementation() == "CPython", "Refcounting")
    def test_end_test_releases_variables_without_cyclic_gc(self):
        scopes = VariableScopes(RobotSettings())
        scopes.start_suite()
        scopes.set_suite("${suite_value}", "keep me")
        scopes.start_test()
        scopes.set_local("${local_value}", set())
        scopes.set_test("${test_value}", set())
        local_ref = weakref.ref(scopes["${local_value}"])
        test_ref = weakref.ref(scopes["${test_value}"])

        if gc.isenabled():
            self.addCleanup(gc.enable)
        gc.disable()
        scopes.end_test()

        self.assertIsNone(local_ref())
        self.assertIsNone(test_ref())
        self.assertEqual(scopes["${suite_value}"], "keep me")


if __name__ == "__main__":
    unittest.main()
