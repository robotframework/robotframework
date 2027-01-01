*** Settings ***
Resource          atest_resource.robot

*** Variables ***
${MESSAGE}        Error occurred and exit-on-error mode is in use.
${LISTENER}       --listener "${DATADIR}/cli/error/EndTestError.py"

*** Test Cases ***
Parsing error
    [Setup]    Run Tests    --exitonerror    misc/pass_and_fail.robot cli/error/parsing_error.robot misc/normal.robot
    Skipped due to error    Pass    Fail    Parsing Error   First One    Second One
    Teardowns not executed    Parsing Error

Import error
    [Setup]    Run Tests    --exitonerror    misc/pass_and_fail.robot cli/error/import_error.robot misc/normal.robot
    Executed normally    Pass    Fail
    Skipped due to error    Import Error   First One    Second One
    Teardowns not executed    Import Error

Parsing error in imported resource
    [Setup]    Run Tests    --exitonerror    misc/pass_and_fail.robot cli/error/resource_error.robot misc/normal.robot
    Executed normally    Pass    Fail
    Skipped due to error    Resource Error   First One    Second One
    Teardowns not executed    Resource Error

Runtime error
    [Setup]    Run Tests    --exitonerror    misc/pass_and_fail.robot cli/error/runtime_error.robot misc/normal.robot
    Executed normally    Pass    Fail    Before Error
    Failed due to error    Runtime Error
    Skipped due to error    After Error   First One    Second One
    Teardowns executed    Runtime Error

With --SkipTeardownOnExit
    [Setup]    Run Tests    --ExitOnError --SkipTeardownOnExit    misc/pass_and_fail.robot cli/error/runtime_error.robot misc/normal.robot
    Executed normally    Pass    Fail    Before Error
    Failed due to error    Runtime Error
    Skipped due to error    After Error   First One    Second One
    Teardowns not executed    Runtime Error

Error after the final test has passed
    ${result} =    Run Tests    --exitonerror ${LISTENER}    misc/normal.robot
    Should Be Equal    ${SUITE.status}    PASS
    Check Test Case    Second One    PASS
    Should Contain    ${result.stderr}    Error from the final end_test callback.
    Should Be Equal As Integers    ${result.rc}    1

Late error return code options
    [Template]    Verify Late Error Return Code
    ${EMPTY}                             0
    --exitonerror --nostatusrc           0
    --exitonerror --output NONE          1

Warning after the final test has passed
    ${result} =    Run Tests Without Processing Output
    ...    --exitonerror --listener "${DATADIR}/cli/error/EndTestError.py;WARN"    misc/normal.robot
    Should Contain    ${result.stderr}    Warning from the final end_test callback.
    Should Be Equal As Integers    ${result.rc}    0

Late error preserves the failure count
    ${result} =    Run Tests    --exitonerror ${LISTENER}
    ...    misc/pass_and_fail.robot misc/pass_and_fail.robot misc/normal.robot
    Should Contain    ${result.stderr}    Error from the final end_test callback.
    Should Be Equal As Integers    ${result.rc}    2

*** Keywords ***
Verify Late Error Return Code
    [Arguments]    ${options}    ${rc}
    ${result} =    Run Tests Without Processing Output    ${LISTENER} ${options}    misc/normal.robot
    Should Contain    ${result.stderr}    Error from the final end_test callback.
    Should Be Equal As Integers    ${result.rc}    ${rc}

Executed normally
    [Arguments]    @{tests}
    FOR    ${name}    IN    @{tests}
        Check Test Case    ${name}
    END

Failed due to error
    [Arguments]    ${test}
    Check Test Case    ${test}    FAIL    ${MESSAGE}

Skipped due to error
    [Arguments]    @{tests}
    FOR    ${name}    IN    @{tests}
        ${tc} =    Check Test Case    ${name}    FAIL    ${MESSAGE}
        Should Contain    ${tc.tags}    robot:exit
    END

Teardowns not executed
    [Arguments]    ${name}
    ${suite} =    Get Test Suite    ${name}
    Teardown Should Not Be Defined    ${suite}
    ${tc} =    Check Test Case    ${name}    FAIL    ${MESSAGE}
    Teardown Should Not Be Defined    ${tc}

Teardowns executed
    [Arguments]    ${name}
    ${suite} =    Get Test Suite    ${name}
    Should Be Equal    ${suite.teardown.full_name}    BuiltIn.No Operation
    ${tc} =    Check Test Case    ${name}    FAIL    ${MESSAGE}
    Should Be Equal    ${tc.teardown.full_name}    BuiltIn.No Operation
