*** Settings ***
Suite Setup       Create Test Data
Suite Teardown    Remove Directory    ${SOURCE}    recursive
Resource          atest_resource.robot

*** Test Cases ***
Exclusion Takes Precedence Over Inclusion
    Run Tests
    ...    --parse-include *.robot --ParseExclude SKIP*.ROBOT --parse-exclude "${MAIN}/broken"
    ...    "${MAIN}"
    Should Contain Tests    ${SUITE}    Keep    Nested
    Should Be Equal    ${SUITE.doc}    Retained initialization
    Stderr Should Be Empty

File Paths And Recursive Globs
    Run Tests
    ...    --parseexclude "${MAIN}/skip_this.robot" --parseexclude "${MAIN}/**/nested.robot" --parseexclude "${MAIN}/broken"
    ...    "${MAIN}"
    Should Contain Tests    ${SUITE}    Keep

Explicit File Ignores Exclusion
    Run Tests    --parseexclude *.robot    "${MAIN}/skip_this.robot"
    Should Contain Tests    ${SUITE}    Skip This

Exclusion Does Not Enable New Extensions
    Run Tests    --parseexclude no-match.txt --parseexclude "${MAIN}/broken"    "${MAIN}"
    Should Contain Tests    ${SUITE}    Keep    Nested    Skip This

Multiple Sources With One Source Excluded
    Run Tests    --parseexclude "${MAIN}"    "${MAIN}" "${OTHER}"
    Should Contain Tests    ${SUITE}    Second

Multiple Sources With All Tests Excluded
    ${result} =    Run Tests Without Processing Output    --parseexclude *.robot    "${MAIN}" "${OTHER}"
    Should Be Equal    ${result.rc}    ${252}
    Stderr Should Contain    Suite 'Main & Other' contains no tests or tasks.
    ${result} =    Run Tests    --parseexclude *.robot --runemptysuite    "${MAIN}" "${OTHER}"
    Should Be Equal    ${result.rc}    ${0}
    Should Be Equal As Integers    ${SUITE.test_count}    0

*** Keywords ***
Create Test Data
    ${source} =    Evaluate    tempfile.mkdtemp(prefix="parse-exclude-")    modules=tempfile
    VAR    ${SOURCE}    ${source}    scope=SUITE
    VAR    ${MAIN}    ${SOURCE}/main    scope=SUITE
    VAR    ${OTHER}    ${SOURCE}/other    scope=SUITE
    Create Test File    ${MAIN}/keep.robot    Keep
    Create Test File    ${MAIN}/skip_this.robot    Skip This
    Create Test File    ${MAIN}/deep/inside/nested.robot    Nested
    Create Test File    ${MAIN}/extra.txt    Extra
    Create Test File    ${OTHER}/second.robot    Second
    Create File    ${MAIN}/__init__.robot    *** Settings ***\nDocumentation\tRetained initialization\n
    Create File    ${MAIN}/broken/__init__.robot    *** Settings ***\nInvalid Setting\tvalue\n
    Create File    ${MAIN}/broken/broken.robot    *** Settings ***\nInvalid Setting\tvalue\n

Create Test File
    [Arguments]    ${path}    ${name}
    Create File    ${path}    *** Test Cases ***\n${name}\n\tNo Operation\n
