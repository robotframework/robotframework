*** Settings ***
Test Teardown     Test Cleanup
Suite Teardown    Suite Cleanup

*** Test Cases ***
First
    Outer
    Log    Last dry-run item

Second
    No Operation

*** Keywords ***
Outer
    Nested
    No Operation

Nested
    No Operation
    No Operation

Test Cleanup
    No Operation

Suite Cleanup
    No Operation
