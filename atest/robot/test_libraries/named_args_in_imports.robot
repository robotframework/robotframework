*** Settings ***
Suite Setup     Run Tests  ${EMPTY}  test_libraries/named_args_in_imports.robot
Resource        atest_resource.robot

*** Test Cases ***
Check kw arguments
    Check Test Case  ${TESTNAME}

Normal Named Arguments
    Check Test Case  ${TESTNAME}

Non String Value
    Check Test Case  ${TESTNAME}

Named Argument Syntax Doesn't Work Inside Variable
    Check Test Case  ${TESTNAME}

WITH NAME Doesn't Work Inside Variable
    Check Test Case  ${TESTNAME}

Changing a variable does not affect the current instance
    Check Test Case  ${TESTNAME}

New instance uses current variable values
    Check Test Case  ${TESTNAME}

Invalid listener arguments fail only the affected test
    Check Test Case  ${TESTNAME}

Listener is registered again with valid arguments
    Check Test Case  ${TESTNAME}

