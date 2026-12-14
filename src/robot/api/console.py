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

"""This module exposes built-in console loggers that external loggers can extend.

Module contents:

- [BaseConsole][robot.output.console.base.BaseConsole] base class.
- [VerboseConsole][robot.output.console.verbose.VerboseConsole] that implements `--console verbose`.
- [DottedConsole][robot.output.console.dotted.DottedConsole] that implements `--console dotted`.
- [QuietConsole][robot.output.console.quiet.QuietConsole] that implements `--console quiet`.
- [NoneConsole][robot.output.console.quiet.NoneConsole] that implements `--console none`.
- [ResultFile][robot.output.loggerapi.ResultFile] that can be used in type hints when overriding
  the `result_file` hook method.

These classes are implemented elsewhere, but external tools should always import
them via [robot.api.console][].

New in Robot Framework 7.5.
"""

from robot.output import ResultFile as ResultFile
from robot.output.console import (
    BaseConsole as BaseConsole,
    DottedConsole as DottedConsole,
    NoneConsole as NoneConsole,
    QuietConsole as QuietConsole,
    VerboseConsole as VerboseConsole,
)
