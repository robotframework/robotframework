*** Settings ***
Test Tags    -group:*    group: 3    -${TAG}    \-literal    ${VAR}    T_ags

*** Variables ***
${TAG}    inherited
${VAR}    -variable

*** Test Cases ***
Remove inherited tags
    No Operation

Remove more tags
    [Tags]    -child    -group:*    init file
    No Operation
