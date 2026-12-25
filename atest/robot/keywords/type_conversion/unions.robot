*** Settings ***
Suite Setup       Run Tests    ${EMPTY}    keywords/type_conversion/unions.robot
Resource          atest_resource.robot

*** Test Cases ***
Union
    Check Test Case    ${TESTNAME}

Union with None and without str
    Check Test Case    ${TESTNAME}

Union with None and str
    Check Test Case    ${TESTNAME}

Union with bool and None
    Check Test Case    ${TESTNAME}

Union with bool and int
    Check Test Case    ${TESTNAME}

Union with bool and Literal
    Check Test Case    ${TESTNAME}

Bool with None default
    Check Test Case    ${TESTNAME}

Union with ABC
    Check Test Case    ${TESTNAME}

Union with Any
    Check Test Case    ${TESTNAME}

Union with object
    Check Test Case    ${TESTNAME}

Union with subscripted generics
    Check Test Case    ${TESTNAME}

Union with subscripted generics and str
    Check Test Case    ${TESTNAME}

Union with TypedDict
    Check Test Case    ${TESTNAME}

Union with str and TypedDict
    Check Test Case    ${TESTNAME}

Union with item not liking isinstance
    Check Test Case    ${TESTNAME}

Union with item failing with other exception than ValueError
    Check Test Case    ${TESTNAME}

Argument not matching union
    Check Test Case    ${TESTNAME}

Union with unrecognized type
    Check Test Case    ${TESTNAME}

Union with only unrecognized types
    Check Test Case    ${TESTNAME}

Multiple types using tuple
    Check Test Case    ${TESTNAME}

Argument not matching tuple types
    Check Test Case    ${TESTNAME}

Optional argument
    Check Test Case    ${TESTNAME}

Optional argument with default
    Check Test Case    ${TESTNAME}

Optional string with None default
    Check Test Case    ${TESTNAME}

String with None default
    Check Test Case    ${TESTNAME}

Avoid unnecessary conversion
    Check Test Case    ${TESTNAME}

Avoid unnecessary conversion with ABC
    Check Test Case    ${TESTNAME}

Default value type
    Check Test Case    ${TESTNAME}

Default value type with unrecognized type
    Check Test Case    ${TESTNAME}

Union with invalid types
    Check Test Case    ${TESTNAME}

Tuple with invalid types
    Check Test Case    ${TESTNAME}

Union without types
    Check Test Case    ${TESTNAME}
    Check Log Message    ${ERRORS}[1]    Error in library 'unions': Adding keyword 'union_without_types' failed: Union cannot be empty.    ERROR

Empty tuple
    Check Test Case    ${TESTNAME}
    Check Log Message    ${ERRORS}[0]    Error in library 'unions': Adding keyword 'empty_tuple' failed: Union cannot be empty.    ERROR
