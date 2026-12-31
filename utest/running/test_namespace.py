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

    def test_aliased_and_transitive_resource_imports_do_not_conflict(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            common = tmp / "common.resource"
            helper = tmp / "helper.resource"
            other = tmp / "other.resource"
            common.write_text(
                "*** Keywords ***\n"
                "Outer\n"
                "    ${res} =    Inner\n"
                "    RETURN    ${res}\n\n"
                "Inner\n"
                "    RETURN    inner-ran\n",
                encoding="utf-8",
            )
            helper.write_text(
                f"*** Settings ***\nResource    {common.as_posix()}\n\n"
                "*** Keywords ***\nHelper\n    ${res} =    Outer\n    RETURN    ${res}\n",
                encoding="utf-8",
            )
            other.write_text(
                "*** Keywords ***\nInner\n    RETURN    from-other\n",
                encoding="utf-8",
            )
            suite = TestSuite.from_string(
                f"""\
*** Settings ***
Resource    {helper.as_posix()}
Resource    {common.as_posix()}    AS    A
Resource    {common.as_posix()}    AS    B

*** Test Cases ***
Transitive Unaliased And Aliased Imports Work
    ${{res}} =    Helper
    Should Be Equal    ${{res}}    inner-ran

Multiple Aliases Of Same Resource Do Not Conflict On Sibling Calls
    ${{res}} =    A.Outer
    Should Be Equal    ${{res}}    inner-ran

Search Order Applies Before Same Resource Deduplication
    Set Library Search Order    B    A
    ${{res}} =    Outer
    Should Be Equal    ${{res}}    inner-ran
"""
            )
            with open(os.devnull, "w", encoding="utf-8") as devnull:
                result = suite.run(output=None, log=None, report=None, stdout=devnull)
            assert_equal(result.return_code, 0)

            ambiguous_suite = TestSuite.from_string(
                f"""\
*** Settings ***
Resource    {common.as_posix()}
Resource    {other.as_posix()}

*** Test Cases ***
Different Resources Still Conflict
    Inner
"""
            )
            with open(os.devnull, "w", encoding="utf-8") as devnull:
                ambiguous_result = ambiguous_suite.run(
                    output=None, log=None, report=None, stdout=devnull
                )
            assert_equal(ambiguous_result.return_code, 1)
