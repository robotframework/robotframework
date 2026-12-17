*** Settings ***
Suite Setup       Create input files
Suite Teardown    Remove Directory    ${INPUT DIRECTORY}    recursive
Resource          rebot_cli_resource.robot

*** Test Cases ***
No tests in file
    Rebot empty suite    --processemptysuite    "${EMPTY INPUT}"

Empty suite after filtering by tags
    Rebot empty suite    --ProcessEmptySuite --include nonex    "${POPULATED INPUT}"

Empty suite after filtering by names
    Rebot empty suite    --ProcessEmpty --test nonex    "${POPULATED INPUT}"

Empty multi source suite after filtering
    Rebot empty suite    --ProcessE --test nonex    "${POPULATED INPUT}" "${POPULATED INPUT}"

Empty input is omitted when combining results by default
    Run Rebot    ${EMPTY}    "${EMPTY INPUT}" "${NESTED INPUT}"
    Should Be Equal    ${SUITE.name}    Nested
    Should Contain Suites    ${SUITE}    Nested
    Should Contain Suites    ${SUITE.suites[0]}    Empty    Normal
    Should Contain Tests    ${SUITE}    First One    Second One
    Length Should Be    ${ERRORS}    1
    Check Log Message    ${ERRORS[0]}    Error from the empty input    ERROR
    Stderr Should Be Empty

Empty input is retained with --processemptysuite
    Run Rebot    --processemptysuite    "${EMPTY INPUT}" "${POPULATED INPUT}"
    Should Be Equal    ${SUITE.name}    Empty & Normal
    Should Contain Suites    ${SUITE}    Empty    Normal
    Should Be Empty    ${SUITE.suites[0].tests}
    Should Contain Tests    ${SUITE.suites[1]}    First One    Second One

Combining only empty inputs fails by default
    ${result} =    Run Rebot Without Processing Output    ${EMPTY}    "${EMPTY INPUT}" "${EMPTY INPUT}"
    Should Be Equal    ${result.rc}    ${252}
    Stderr Should Contain    Suite 'Empty & Empty' contains no tests.

Only empty inputs with --processemptysuite
    ${result} =    Run Rebot    --processemptysuite    "${EMPTY INPUT}" "${EMPTY INPUT}"
    Should Be Equal    ${result.rc}    ${0}
    Should Be Equal    ${SUITE.name}    Empty & Empty
    Should Contain Suites    ${SUITE}    Empty    Empty
    Should Be Equal As Integers    ${SUITE.test_count}    0

*** Keywords ***
Create input files
    ${directory} =    Evaluate    tempfile.mkdtemp(prefix="rebot-empty-inputs-")    modules=tempfile
    VAR    ${INPUT DIRECTORY}    ${directory}    scope=SUITE
    VAR    ${EMPTY INPUT}    ${directory}/empty.xml    scope=SUITE
    VAR    ${POPULATED INPUT}    ${directory}/populated.xml    scope=SUITE
    VAR    ${NESTED INPUT}    ${directory}/nested.xml    scope=SUITE
    Run Tests Without Processing Output    --name Empty --include nonex --runemptysuite    ${TEST FILE}
    Move File    ${OUTFILE}    ${EMPTY INPUT}
    Run Tests To Create Input File For Rebot    ${TEST FILE}    ${POPULATED INPUT}
    Run Rebot Without Processing Output    --name Nested --processemptysuite    "${EMPTY INPUT}" "${POPULATED INPUT}"
    Move File    ${OUTFILE}    ${NESTED INPUT}
    ${xml} =    Add Element    ${EMPTY INPUT}
    ...    <msg level="ERROR" time="2026-01-01T00:00:00">Error from the empty input</msg>
    ...    xpath=errors
    Save XML    ${xml}    ${EMPTY INPUT}

Rebot empty suite
    [Arguments]    ${options}    ${sources}
    Run rebot    ${options} -l log.html -r report.html    ${sources}
    Should be empty    ${SUITE.tests}
    Should be empty    ${SUITE.suites}
    Stderr should be empty
