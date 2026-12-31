*** Settings ***
Library  NamedArgsImportLibrary.py  arg2=value2  WITH NAME  NormalNamed
Library  NamedArgsImportLibrary.py  ${arg}  WITH NAME  NotNamed
Library  NamedArgsImportLibrary.py  arg2=${666}  WITH NAME  NonStringValue
Library  NamedArgsImportLibrary.py  @{ARGS}
Library  NamedArgsImportLibrary.py  kw1=arg1  kw2=arg2  kw3=arg3   WITH NAME   KwArgs
Library  NamedArgsImportLibrary.py  initial  arg2=initial    AS  Fixed
Library  NamedArgsImportLibrary.py  ${value}  arg2=${value}  AS  Changing
Library  as_listener/listenerlibrary.py  @{listener args}  AS  Listener


*** Variables ***
${ARG}   arg2=seppo
@{ARGS}  WITH NAME  NotWorks
${VALUE}  initial
@{LISTENER ARGS}


*** Test Cases ***
Check kw arguments
    KwArgs.Check init arguments  ${null}  ${null}  kw1=arg1  kw2=arg2  kw3=arg3

Normal Named Arguments
    NormalNamed.Check Init Arguments  ${NONE}  value2

Non String Value
    NonStringValue.Check Init Arguments  ${NONE}  ${666}

Named Argument Syntax Doesn't Work Inside Variable
    NotNamed.Check Init Arguments  arg2\=seppo  ${NONE}

WITH NAME Doesn't Work Inside Variable
    [Documentation]  FAIL  No keyword with name 'NotWorks.Check Init Arguments' found.
    NamedArgsImportLibrary.Check Init Arguments  WITH NAME  NotWorks
    NotWorks.Check Init Arguments  ${NONE}  ${NONE}

Changing a variable does not affect the current instance
    Changing.Check Init Arguments  initial  initial
    Set Suite Variable  ${value}  updated
    Changing.Check Init Arguments  initial  initial
    VAR  ${local}  dynamic
    Import Library  ${CURDIR}/NamedArgsImportLibrary.py  ${local}  AS  Runtime

New instance uses current variable values
    Changing.Check Init Arguments  updated  updated
    Fixed.Check Init Arguments  initial  initial
    Runtime.Check Init Arguments  dynamic  ${NONE}
    [Teardown]  Set Suite Variable  @{listener args}  invalid

Invalid listener arguments fail only the affected test
    [Documentation]  FAIL  Library 'Listener.__init__' expected 0 arguments, got 1.
    Listener.Get Events
    [Teardown]  Set Suite Variable  @{listener args}  @{EMPTY}

Listener is registered again with valid arguments
    Listener.Events Should Be  Start test: ${TESTNAME}  Start kw: Listener.Events Should Be
