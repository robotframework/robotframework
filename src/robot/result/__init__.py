#  Copyright 2008-2015 Nokia Networks
#  Copyright 2016-     Robot Framework Foundation
#
#  Licensed under the Apache License, Version 2.0 (the "License");
#  you may not use this file except in compliance with the License.
#  You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
#  Unless required by applicable law or agreed to in writing, software
#  distributed under the License is distributed on an "AS IS" BASIS,
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#  See the License for the specific language governing permissions and
#  limitations under the License.

"""Implements parsing execution results from XML output files.

The main public API of this package consists of the [ExecutionResult][robot.result.resultbuilder.ExecutionResult]
factory method, that returns [Result][robot.result.executionresult.Result] objects, and of the
[ResultVisitor][robot.result.visitor.ResultVisitor] abstract class, that eases further processing
the results. It is recommended to import these public entry-points via the
[robot.api][] package like in the example below.

The model objects defined in the [robot.result.model][] module are also
part of the public API. They are used inside the [Result][robot.result.executionresult.Result] object,
and they can also be inspected and modified as part of the normal test
execution by using [pre-Rebot modifiers](http://robotframework.org/robotframework/latest/RobotFrameworkUserGuide.html#programmatic-modification-of-results) and [listeners](http://robotframework.org/robotframework/latest/RobotFrameworkUserGuide.html#listener-interface). These model
objects are not exposed via [robot.api][], but they can be imported
from [robot.result][] if needed.

## Example

```python
#!/usr/bin/env python

\"\"\"Usage: check_test_times.py seconds inpath [outpath]

Reads test execution result from an output XML file and checks that no test
took longer than given amount of seconds to execute.

Optional `outpath` specifies where to write processed results. If not given,
results are written over the original file.
\"\"\"

import sys
from robot.api import ExecutionResult, ResultVisitor
from robot.result.model import TestCase


class ExecutionTimeChecker(ResultVisitor):

    def __init__(self, max_seconds: float):
        self.max_milliseconds = max_seconds * 1000

    def visit_test(self, test: TestCase):
        if test.status == 'PASS' and test.elapsedtime > self.max_milliseconds:
            test.status = 'FAIL'
            test.message = 'Test execution took too long.'


def check_tests(seconds, inpath, outpath=None):
    result = ExecutionResult(inpath)
    result.visit(ExecutionTimeChecker(float(seconds)))
    result.save(outpath)


if __name__ == '__main__':
    try:
        check_tests(*sys.argv[1:])
    except TypeError:
        print(__doc__)
```
"""

from .executionresult import Result as Result
from .model import (
    Break as Break,
    Continue as Continue,
    Error as Error,
    For as For,
    ForIteration as ForIteration,
    Group as Group,
    If as If,
    IfBranch as IfBranch,
    Keyword as Keyword,
    Message as Message,
    Return as Return,
    TestCase as TestCase,
    TestSuite as TestSuite,
    Try as Try,
    TryBranch as TryBranch,
    Var as Var,
    While as While,
    WhileIteration as WhileIteration,
)
from .resultbuilder import (
    ExecutionResult as ExecutionResult,
    ExecutionResultBuilder as ExecutionResultBuilder,
)
from .visitor import ResultVisitor as ResultVisitor
