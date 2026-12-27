import os
from pathlib import Path
import pkgutil
import tempfile
import unittest

from robot import libraries
from robot.running import namespace, TestSuite
from robot.utils.asserts import assert_equal


class TestNamespace(unittest.TestCase):

    def test_standard_library_names(self):
        module_path = os.path.dirname(libraries.__file__)
        exp_libs = (
            name
            for _, name, _ in pkgutil.iter_modules([module_path])
            if name[0].isupper() and not name.startswith("Deprecated")
        )
        assert_equal(set(exp_libs), namespace.STDLIBS)

    def test_resource_import_with_alias(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            res_a = tmp / "common.resource"
            res_b = tmp / "other" / "common.resource"
            res_b.parent.mkdir()
            res_a.write_text(
                "*** Keywords ***\nGet Value\n    RETURN    from-a\n",
                encoding="utf-8",
            )
            res_b.write_text(
                "*** Keywords ***\nGet Value\n    RETURN    from-b\n",
                encoding="utf-8",
            )
            suite = TestSuite.from_string(
                f"""\
*** Settings ***
Resource    {res_a.as_posix()}    AS    ResA
Resource    {res_b.as_posix()}    WITH NAME    ${{RES_B_ALIAS}}

*** Variables ***
${{RES_B_ALIAS}}    ResB

*** Test Cases ***
Aliased Resources Disambiguate Keywords
    ${{a}} =    ResA.Get Value
    ${{b}} =    ResB.Get Value
    Should Be Equal    ${{a}}    from-a
    Should Be Equal    ${{b}}    from-b

Same Resource Can Be Imported With Another Alias Dynamically
    Import Resource    {res_a.as_posix()}    AS    DynamicA
    ${{d}} =    DynamicA.Get Value
    Should Be Equal    ${{d}}    from-a
"""
            )
            with open(os.devnull, "w", encoding="utf-8") as devnull:
                result = suite.run(output=None, log=None, report=None, stdout=devnull)
            assert_equal(result.return_code, 0)
