*** Settings ***
Resource          cli_resource.robot

*** Test Cases ***
Browser time zone by default
    Run Tests    --log log.html --report report.html    ${TEST FILE}
    Check Time Zone Offset    null

UTC and fixed offsets
    [Template]    Run With Display Time Zone
    UTC       0
    +05:45    345
    -03:30    -210

Rebot can change the display time zone
    Run Tests    --displaytimezone UTC    ${TEST FILE}
    Copy File    ${OUTFILE}    ${OUTFILE COPY}
    Run Rebot    --displaytimezone -00:30 --log log.html --report report.html    ${OUTFILE COPY}
    Check Time Zone Offset    -30

Invalid display time zone
    FOR    ${zone}    IN    +24:00    -02:60    05:00    +1:00    unknown
        Run Should Fail    --displaytimezone ${zone} ${SUITE_SOURCE}
        ...    Invalid value for option '--displaytimezone': Expected 'UTC' or an offset like '+05:30', got '${zone}'.
    END

*** Keywords ***
Run With Display Time Zone
    [Arguments]    ${zone}    ${offset}
    Run Tests    --displaytimezone ${zone} --log log.html --report report.html    ${TEST FILE}
    Check Time Zone Offset    ${offset}

Check Time Zone Offset
    [Arguments]    ${offset}
    FOR    ${file}    IN    log.html    report.html
        ${html} =    Get File    ${OUTDIR}/${file}
        Should Contain    ${html}    "timeZoneOffset":${offset}
    END
