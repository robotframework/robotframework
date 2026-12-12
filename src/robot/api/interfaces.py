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

"""Optional base classes for libraries and other extensions.

Module contents:

- [DynamicLibrary][robot.api.interfaces.DynamicLibrary] for libraries using the [dynamic library API](http://robotframework.org/robotframework/latest/RobotFrameworkUserGuide.html#dynamic-library-api).
- [HybridLibrary][robot.api.interfaces.HybridLibrary] for libraries using the [hybrid library API](http://robotframework.org/robotframework/latest/RobotFrameworkUserGuide.html#hybrid-library-api).
- [ListenerV2][robot.api.interfaces.ListenerV2] for [listener interface version 2](http://robotframework.org/robotframework/latest/RobotFrameworkUserGuide.html#listener-version-2).
- [ListenerV3][robot.api.interfaces.ListenerV3] for [listener interface version 3](http://robotframework.org/robotframework/latest/RobotFrameworkUserGuide.html#listener-version-3).
- [Parser][robot.api.interfaces.Parser] for [custom parsers](http://robotframework.org/robotframework/latest/RobotFrameworkUserGuide.html#parser-interface). Also
  [TestDefaults][robot.running.builder.settings.TestDefaults] used in [Parser][robot.api.interfaces.Parser]
  type hints is exposed via this module.
- Type definitions used by the aforementioned classes.

Main benefit of using these base classes is that editors can provide automatic
completion, documentation and type information. Their usage is not required.
Notice also that libraries typically use the static API and do not need any
base class.

!!! note

    These classes are not exposed via the top level [robot.api][]
    package and need to be imported via [robot.api.interfaces][].

This module is new in Robot Framework 6.1.
"""

import sys
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Mapping, Sequence, TypedDict, Union

if sys.version_info >= (3, 10):
    from types import UnionType
else:
    UnionType = type

from robot import result, running
from robot.output import ResultFile as ResultFile
from robot.running import TestDefaults as TestDefaults, TestSuite

# Type aliases used by DynamicLibrary and HybridLibrary.
Name = str
PositArgs = Sequence[Any]
NamedArgs = Mapping[str, Any]
Documentation = str
Arguments = Sequence[
    Union[
        str,                   # Name with possible default like `"arg"` or `"arg=1"`.
        "tuple[str]",          # Name without a default like `("arg",)`.
        "tuple[str, Any]"      # Name and default like `("arg", 1)`.
    ]
]  # fmt: skip
TypeHint = Union[
    type,                      # Actual type.
    str,                       # Type name or alias.
    UnionType,                 # Union syntax (e.g. `int | float`).
    "tuple[TypeHint, ...]"     # Tuple of type hints. Behaves like a union.
]  # fmt: skip
TypeHints = Union[
    Mapping[str, TypeHint],    # Types by name.
    Sequence["TypeHint | None"]  # Types by position.
]  # fmt: skip
Tags = Sequence[str]
Source = str


class DynamicLibrary(ABC):
    """Optional base class for libraries using the dynamic library API.

    The dynamic library API makes it possible to dynamically specify
    what keywords a library implements and run them by using
    [get_keyword_names][robot.api.interfaces.DynamicLibrary.get_keyword_names] and [run_keyword][robot.api.interfaces.DynamicLibrary.run_keyword] methods, respectively.
    In addition to that it has various optional methods for returning more
    information about the implemented keywords to Robot Framework.
    """

    @abstractmethod
    def get_keyword_names(self) -> Sequence[Name]:
        """Return names of the keywords this library implements.

        Returns:
            Keyword names as a list of strings.

        `name` passed to other methods is always in the same format as
        returned by this method.
        """
        raise NotImplementedError

    @abstractmethod
    def run_keyword(self, name: Name, args: PositArgs, named: NamedArgs) -> Any:
        """Execute the specified keyword using the given arguments.

        Args:
            name: Keyword name as a string.
            args: Positional arguments as a list.
            named: Named arguments as a dictionary.

        Returns:
            Keyword's return value.

        Raises:
            Exception: Reporting FAIL status. Any exception fails the keyword.
            robot.api.exceptions.SkipExecution: Reporting SKIP status.

        Reporting status, logging, returning values, etc. is handled the same
        way as with the normal static library API.
        """
        raise NotImplementedError

    def get_keyword_documentation(self, name: Name) -> "Documentation | None":
        """Optional method to return keyword documentation.

        The first logical line of keyword documentation is shown in
        the execution log under the executed keyword. The whole
        documentation is shown in documentation generated by Libdoc.

        Args:
            name: Keyword name as a string.

        Returns:
            Documentation as a string or `None` if there is no
                documentation.

        This method is also used to get the overall library documentation as
        well as documentation related to importing the library. They are
        got by calling this method with special names `__intro__` and
        `__init__`, respectively.
        """
        return None

    def get_keyword_arguments(self, name: Name) -> "Arguments | None":
        """Optional method to return keyword's argument specification.

        Returned information is used during execution for argument validation.
        In addition to that, arguments are shown in documentation generated
        by Libdoc.

        Args:
            name: Keyword name as a string.

        Returns:
            Argument specification using format explained below.

        Argument specification defines what arguments the keyword accepts.
        Returning `None` means that the keyword accepts any arguments.
        Accepted arguments are returned as a list using these rules:

        - Normal arguments are specified as a list of strings like
          `['arg1', 'arg2']`. An empty list denotes that the keyword
          accepts no arguments.
        - Varargs must have a `*` prefix like `['*numbers']`. There can
          be only one varargs, and it must follow normal arguments.
        - Arguments after varargs like `['*items', 'arg']` are considered
          named-only arguments.
        - If keyword does not accept varargs, a lone `*` can be used
          as a separator between normal and named-only arguments like
          `['normal', '*', 'named']`.
        - Kwargs must have a `**`  prefix like `['**config']`. There can
          be only one kwargs, and it must be last.

        Both normal arguments and named-only arguments can have default values:

        - Default values can be embedded to argument names so that they are
          separated with the equal sign like `name=default`. In this case
          the default value type is always a string.
        - Alternatively arguments and their default values can be represented
          as two-tuples like `('name', 'default')`. This allows non-string
          default values and automatic argument conversion based on them.
        - Arguments without default values can also be specified as tuples
          containing just the name like `('name',)`.
        - With normal arguments, arguments with default values must follow
          arguments without them. There is no such restriction with named-only
          arguments.
        """
        return None

    def get_keyword_types(self, name: Name) -> "TypeHints | None":
        """Optional method to return keyword's type specification.

        Type information is used for automatic argument conversion during
        execution. It is also shown in documentation generated by Libdoc.

        Args:
            name: Keyword name as a string.

        Returns:
            Type specification as a dictionary, as a list, or as `None`
                if type information is not known.

        Type information can be mapped to arguments returned by
        [get_keyword_names][robot.api.interfaces.DynamicLibrary.get_keyword_names] either by names using a dictionary or
        by position using a list. For example, if a keyword has argument
        specification `['arg', 'second']`, it would be possible to return
        types both like `{'arg': str, 'second': int}` and `[str, int]`.

        Regardless of the approach that is used, it is not necessary to
        specify types for all arguments. When using a dictionary, some
        arguments can be omitted altogether. When using a list, it is possible
        to use `None` to mark that a certain argument does not have type
        information and arguments at the end can be omitted altogether.

        It is possible to specify that an argument has multiple possible types
        by using unions like `{'arg': Union[int, float]}` or tuples like
        `{'arg': (int, float)}`.

        In addition to specifying types using classes, it is also possible
        to use names or aliases like `{'a': 'int', 'b': 'boolean'}`.
        For an up-to-date list of supported types, names and aliases see
        the User Guide.
        """
        return None

    def get_keyword_tags(self, name: Name) -> "Tags | None":
        """Optional method to return keyword's tags.

        Tags are shown in the execution log and in documentation generated by
        Libdoc. Tags can also be used with various command line options.

        Args:
            name: Keyword name as a string.

        Returns:
            Tags as a list of strings or `None` if there are no tags.
        """
        return None

    def get_keyword_source(self, name: Name) -> "Source | None":
        """Optional method to return keyword's source path and line number.

        Source information is used by IDEs to provide navigation from
        keyword usage to implementation.

        Args:
            name: Keyword name as a string.

        Returns:
            Source as a string in format `path:lineno` or `None`
                if source is not known.

        The general format to return the source is `path:lineno` like
        `/example/Lib.py:42`. If the line number is not known, it is
        possible to return only the path. If the keyword is in the same
        file as the main library class, the path can be omitted and only
        the line number returned like `:42`.

        The source information of the library itself is got automatically from
        the imported library class. The library source path is used with all
        keywords that do not return their own path.
        """
        return None


class HybridLibrary(ABC):
    """Optional base class for libraries using the hybrid library API.

    Hybrid library API makes it easy to specify what keywords a library
    implements by using the [get_keyword_names][robot.api.interfaces.HybridLibrary.get_keyword_names] method. After getting
    keyword names, Robot Framework uses `getattr` to get the actual keyword
    methods exactly like it does when using the normal static library API.
    Keyword name, arguments, documentation, tags, and so on are got directly
    from the keyword method.

    It is possible to implement keywords also outside the main library class.
    In such cases the library needs to have a `__getattr__` method that
    returns desired keyword methods.
    """

    @abstractmethod
    def get_keyword_names(self) -> Sequence[Name]:
        """Return names of the implemented keyword methods as a list of strings.

        Returned names must match names of the implemented keyword methods.
        """
        raise NotImplementedError


class StartSuiteAttributes(TypedDict):
    """Attributes passed to listener v2 `start_suite` method.

    See the User Guide for more information.
    """

    id: str
    longname: str
    doc: str
    metadata: "dict[str, str]"
    source: str
    suites: "list[str]"
    tests: "list[str]"
    totaltests: int
    starttime: str


class EndSuiteAttributes(StartSuiteAttributes):
    """Attributes passed to listener v2 `end_suite` method.

    See the User Guide for more information.
    """

    endtime: str
    elapsedtime: int
    status: str
    statistics: str
    message: str


class StartTestAttributes(TypedDict):
    """Attributes passed to listener v2 `start_test` method.

    See the User Guide for more information.
    """

    id: str
    longname: str
    originalname: str
    doc: str
    tags: "list[str]"
    metadata: "dict[str, str]"
    template: str
    source: str
    lineno: int
    starttime: str


class EndTestAttributes(StartTestAttributes):
    """Attributes passed to listener v2 `end_test` method.

    See the User Guide for more information.
    """

    endtime: str
    elapedtime: int
    status: str
    message: str


class OptionalKeywordAttributes(TypedDict, total=False):
    """Extra attributes passed to listener v2 `start/end_keyword` methods.

    These attributes are included with control structures. For example, with
    IF structures attributes include `condition`.
    """

    # FOR / ITERATION with FOR
    variables: "list[str] | dict[str, str]"
    flavor: str
    values: "list[str]"  # Also RETURN
    # WHILE and IF
    condition: str
    # WHILE
    limit: str
    # EXCEPT
    patterns: "list[str]"
    pattern_type: str
    variable: str


class StartKeywordAttributes(OptionalKeywordAttributes):
    """Attributes passed to listener v2 `start_keyword` method.

    See the User Guide for more information.
    """

    type: str
    kwname: str
    libname: str
    doc: str
    args: "list[str]"
    assign: "list[str]"
    tags: "list[str]"
    source: str
    lineno: "int | None"
    status: str
    starttime: str


class EndKeywordAttributes(StartKeywordAttributes):
    """Attributes passed to listener v2 `end_keyword` method.

    See the User Guide for more information.
    """

    endtime: str
    elapsedtime: int


class MessageAttributes(TypedDict):
    """Attributes passed to listener v2 `log_message` and `messages` methods.

    See the User Guide for more information.
    """

    message: str
    level: str
    timestamp: str
    html: str


class LibraryAttributes(TypedDict):
    """Attributes passed to listener v2 `library_import` method.

    See the User Guide for more information.
    """

    args: "list[str]"
    originalname: str
    source: str
    importer: "str | None"


class ResourceAttributes(TypedDict):
    """Attributes passed to listener v2 `resource_import` method.

    See the User Guide for more information.
    """

    source: str
    importer: "str | None"


class VariablesAttributes(TypedDict):
    """Attributes passed to listener v2 `variables_import` method.

    See the User Guide for more information.
    """

    args: "list[str]"
    source: str
    importer: "str | None"


class ListenerV2:
    """Optional base class for listeners using the listener API version 2."""

    ROBOT_LISTENER_API_VERSION = 2

    def start_suite(self, name: str, attributes: StartSuiteAttributes):
        """Called when a suite starts."""

    def end_suite(self, name: str, attributes: EndSuiteAttributes):
        """Called when a suite ends."""

    def start_test(self, name: str, attributes: StartTestAttributes):
        """Called when a test or task starts."""

    def end_test(self, name: str, attributes: EndTestAttributes):
        """Called when a test or task ends."""

    def start_keyword(self, name: str, attributes: StartKeywordAttributes):
        """Called when a keyword or a control structure like IF starts.

        The type of the started item is in `attributes['type']`. Control
        structures can contain extra attributes that are only relevant to them.
        """

    def end_keyword(self, name: str, attributes: EndKeywordAttributes):
        """Called when a keyword or a control structure like IF ends.

        The type of the started item is in `attributes['type']`. Control
        structures can contain extra attributes that are only relevant to them.
        """

    def log_message(self, message: MessageAttributes):
        """Called when a normal log messages are emitted.

        The messages are typically logged by keywords, but also the framework
        itself logs some messages. These messages end up to output.xml and
        log.html.
        """

    def message(self, message: MessageAttributes):
        """Called when framework's internal messages are emitted.

        Only logged by the framework itself. These messages end up to the syslog
        if it is enabled.
        """

    def library_import(self, name: str, attributes: LibraryAttributes):
        """Called after a library has been imported."""

    def resource_import(self, name: str, attributes: ResourceAttributes):
        """Called after a resource file has been imported."""

    def variables_import(self, name: str, attributes: VariablesAttributes):
        """Called after a variable file has been imported."""

    def output_file(self, path: str):
        """Called when the output file is ready.

        Args:
            path: An absolute path to the output file or
                a string `None` if creating the output file is disabled.
        """

    def log_file(self, path: str):
        """Called when the log file is ready.

        Args:
            path: An absolute path to the log file.

        Not called if creating the log file is disabled.
        """

    def report_file(self, path: str):
        """Called when the report file is ready.

        Args:
            path: An absolute path to the report file.

        Not called if creating the report file is disabled.
        """

    def xunit_file(self, path: str):
        """Called when the xunit compatible output file is ready.

        Args:
            path: An absolute path to the xunit file.

        Only called if creating the xunit file is enabled.
        """

    def debug_file(self, path: str):
        """Called when the debug file is ready.

        Args:
            path: An absolute path to the debug file.

        Only called if creating the debug file is enabled.
        """

    def close(self):
        """Called when the whole execution ends.

        With library listeners called when the library goes out of scope.
        """


class ListenerV3:
    """Optional base class for listeners using the listener API version 3."""

    ROBOT_LISTENER_API_VERSION = 3

    def start_suite(self, data: running.TestSuite, result: result.TestSuite):
        """Called when a suite starts."""

    def end_suite(self, data: running.TestSuite, result: result.TestSuite):
        """Called when a suite ends."""

    def start_test(self, data: running.TestCase, result: result.TestCase):
        """Called when a test or task starts."""

    def end_test(self, data: running.TestCase, result: result.TestCase):
        """Called when a test or task ends."""

    def start_keyword(self, data: running.Keyword, result: result.Keyword):
        """Called when a keyword starts by default.

        This method is called, by default, with user keywords, library keywords
        and when a keyword call is invalid. It is not called, however, if a more
        specific [start_user_keyword][robot.api.interfaces.ListenerV3.start_user_keyword], [start_library_keyword][robot.api.interfaces.ListenerV3.start_library_keyword] or
        [start_invalid_keyword][robot.api.interfaces.ListenerV3.start_invalid_keyword] method is implemented.

        The default implementation calls [start_body_item][robot.api.interfaces.ListenerV3.start_body_item].

        New in Robot Framework 7.0.
        """
        self.start_body_item(data, result)

    def end_keyword(self, data: running.Keyword, result: result.Keyword):
        """Called when a keyword ends by default.

        This method is called, by default, with user keywords, library keywords
        and when a keyword call is invalid. It is not called, however, if a more
        specific [end_user_keyword][robot.api.interfaces.ListenerV3.end_user_keyword], [end_library_keyword][robot.api.interfaces.ListenerV3.end_library_keyword] or
        [end_invalid_keyword][robot.api.interfaces.ListenerV3.end_invalid_keyword] method is implemented.

        The default implementation calls [end_body_item][robot.api.interfaces.ListenerV3.end_body_item].

        New in Robot Framework 7.0.
        """
        self.end_body_item(data, result)

    def start_user_keyword(
        self,
        data: running.Keyword,
        implementation: running.UserKeyword,
        result: result.Keyword,
    ):
        """Called when a user keyword starts.

        The default implementation calls [start_keyword][robot.api.interfaces.ListenerV3.start_keyword].

        New in Robot Framework 7.0.
        """
        self.start_keyword(data, result)

    def end_user_keyword(
        self,
        data: running.Keyword,
        implementation: running.UserKeyword,
        result: result.Keyword,
    ):
        """Called when a user keyword ends.

        The default implementation calls [end_keyword][robot.api.interfaces.ListenerV3.end_keyword].

        New in Robot Framework 7.0.
        """
        self.end_keyword(data, result)

    def start_library_keyword(
        self,
        data: running.Keyword,
        implementation: running.LibraryKeyword,
        result: result.Keyword,
    ):
        """Called when a library keyword starts.

        The default implementation calls [start_keyword][robot.api.interfaces.ListenerV3.start_keyword].

        New in Robot Framework 7.0.
        """
        self.start_keyword(data, result)

    def end_library_keyword(
        self,
        data: running.Keyword,
        implementation: running.LibraryKeyword,
        result: result.Keyword,
    ):
        """Called when a library keyword ends.

        The default implementation calls [start_keyword][robot.api.interfaces.ListenerV3.start_keyword].

        New in Robot Framework 7.0.
        """
        self.end_keyword(data, result)

    def start_invalid_keyword(
        self,
        data: running.Keyword,
        implementation: running.KeywordImplementation,
        result: result.Keyword,
    ):
        """Called when an invalid keyword call starts.

        Keyword may not have been found, there could have been multiple matches,
        or the keyword call itself could have been invalid.

        The default implementation calls [start_keyword][robot.api.interfaces.ListenerV3.start_keyword].

        New in Robot Framework 7.0.
        """
        self.start_keyword(data, result)

    def end_invalid_keyword(
        self,
        data: running.Keyword,
        implementation: running.KeywordImplementation,
        result: result.Keyword,
    ):
        """Called when an invalid keyword call ends.

        Keyword may not have been found, there could have been multiple matches,
        or the keyword call itself could have been invalid.

        The default implementation calls [end_keyword][robot.api.interfaces.ListenerV3.end_keyword].

        New in Robot Framework 7.0.
        """
        self.end_keyword(data, result)

    def start_for(self, data: running.For, result: result.For):
        """Called when a FOR loop starts.

        The default implementation calls [start_body_item][robot.api.interfaces.ListenerV3.start_body_item].

        New in Robot Framework 7.0.
        """
        self.start_body_item(data, result)

    def end_for(self, data: running.For, result: result.For):
        """Called when a FOR loop ends.

        The default implementation calls [end_body_item][robot.api.interfaces.ListenerV3.end_body_item].

        New in Robot Framework 7.0.
        """
        self.end_body_item(data, result)

    def start_for_iteration(
        self,
        data: running.ForIteration,
        result: result.ForIteration,
    ):
        """Called when a FOR loop iteration starts.

        The default implementation calls [start_body_item][robot.api.interfaces.ListenerV3.start_body_item].

        New in Robot Framework 7.0.
        """
        self.start_body_item(data, result)

    def end_for_iteration(
        self,
        data: running.ForIteration,
        result: result.ForIteration,
    ):
        """Called when a FOR loop iteration ends.

        The default implementation calls [end_body_item][robot.api.interfaces.ListenerV3.end_body_item].

        New in Robot Framework 7.0.
        """
        self.end_body_item(data, result)

    def start_while(self, data: running.While, result: result.While):
        """Called when a WHILE loop starts.

        The default implementation calls [start_body_item][robot.api.interfaces.ListenerV3.start_body_item].

        New in Robot Framework 7.0.
        """
        self.start_body_item(data, result)

    def end_while(self, data: running.While, result: result.While):
        """Called when a WHILE loop ends.

        The default implementation calls [end_body_item][robot.api.interfaces.ListenerV3.end_body_item].

        New in Robot Framework 7.0.
        """
        self.end_body_item(data, result)

    def start_while_iteration(
        self,
        data: running.WhileIteration,
        result: result.WhileIteration,
    ):
        """Called when a WHILE loop iteration starts.

        The default implementation calls [start_body_item][robot.api.interfaces.ListenerV3.start_body_item].

        New in Robot Framework 7.0.
        """
        self.start_body_item(data, result)

    def end_while_iteration(
        self,
        data: running.WhileIteration,
        result: result.WhileIteration,
    ):
        """Called when a WHILE loop iteration ends.

        The default implementation calls [end_body_item][robot.api.interfaces.ListenerV3.end_body_item].

        New in Robot Framework 7.0.
        """
        self.end_body_item(data, result)

    def start_group(self, data: running.Group, result: result.Group):
        """Called when a GROUP starts.

        The default implementation calls [start_body_item][robot.api.interfaces.ListenerV3.start_body_item].

        New in Robot Framework 7.2.
        """
        self.start_body_item(data, result)

    def end_group(self, data: running.Group, result: result.Group):
        """Called when a GROUP ends.

        The default implementation calls [end_body_item][robot.api.interfaces.ListenerV3.end_body_item].

        New in Robot Framework 7.2.
        """
        self.end_body_item(data, result)

    def start_if(self, data: running.If, result: result.If):
        """Called when an IF/ELSE structure starts.

        The default implementation calls [start_body_item][robot.api.interfaces.ListenerV3.start_body_item].

        New in Robot Framework 7.0.
        """
        self.start_body_item(data, result)

    def end_if(self, data: running.If, result: result.If):
        """Called when an IF/ELSE structure ends.

        The default implementation calls [end_body_item][robot.api.interfaces.ListenerV3.end_body_item].

        New in Robot Framework 7.0.
        """
        self.end_body_item(data, result)

    def start_if_branch(self, data: running.IfBranch, result: result.IfBranch):
        """Called when an individual IF/ELSE branch starts.

        The default implementation calls [start_body_item][robot.api.interfaces.ListenerV3.start_body_item].

        New in Robot Framework 7.0.
        """
        self.start_body_item(data, result)

    def end_if_branch(self, data: running.IfBranch, result: result.IfBranch):
        """Called when an individual IF/ELSE branch ends.

        The default implementation calls [end_body_item][robot.api.interfaces.ListenerV3.end_body_item].

        New in Robot Framework 7.0.
        """
        self.end_body_item(data, result)

    def start_try(self, data: running.Try, result: result.Try):
        """Called when a TRY/EXCEPT structure starts.

        The default implementation calls [start_body_item][robot.api.interfaces.ListenerV3.start_body_item].

        New in Robot Framework 7.0.
        """
        self.start_body_item(data, result)

    def end_try(self, data: running.Try, result: result.Try):
        """Called when a TRY/EXCEPT structure ends.

        The default implementation calls [end_body_item][robot.api.interfaces.ListenerV3.end_body_item].

        New in Robot Framework 7.0.
        """
        self.end_body_item(data, result)

    def start_try_branch(self, data: running.TryBranch, result: result.TryBranch):
        """Called when an individual TRY/EXCEPT branch starts.

        The default implementation calls [start_body_item][robot.api.interfaces.ListenerV3.start_body_item].

        New in Robot Framework 7.0.
        """
        self.start_body_item(data, result)

    def end_try_branch(self, data: running.TryBranch, result: result.TryBranch):
        """Called when an individual TRY/EXCEPT branch ends.

        The default implementation calls [end_body_item][robot.api.interfaces.ListenerV3.end_body_item].

        New in Robot Framework 7.0.
        """
        self.end_body_item(data, result)

    def start_var(self, data: running.Var, result: result.Var):
        """Called when VAR starts.

        The default implementation calls [start_body_item][robot.api.interfaces.ListenerV3.start_body_item].

        New in Robot Framework 7.0.
        """
        self.start_body_item(data, result)

    def end_var(self, data: running.Var, result: result.Var):
        """Called when VAR ends.

        The default implementation calls [end_body_item][robot.api.interfaces.ListenerV3.end_body_item].

        New in Robot Framework 7.0.
        """
        self.end_body_item(data, result)

    def start_break(self, data: running.Break, result: result.Break):
        """Called when BREAK starts.

        The default implementation calls [start_body_item][robot.api.interfaces.ListenerV3.start_body_item].

        New in Robot Framework 7.0.
        """
        self.start_body_item(data, result)

    def end_break(self, data: running.Break, result: result.Break):
        """Called when BREAK ends.

        The default implementation calls [end_body_item][robot.api.interfaces.ListenerV3.end_body_item].

        New in Robot Framework 7.0.
        """
        self.end_body_item(data, result)

    def start_continue(self, data: running.Continue, result: result.Continue):
        """Called when CONTINUE starts.

        The default implementation calls [start_body_item][robot.api.interfaces.ListenerV3.start_body_item].

        New in Robot Framework 7.0.
        """
        self.start_body_item(data, result)

    def end_continue(self, data: running.Continue, result: result.Continue):
        """Called when CONTINUE ends.

        The default implementation calls [end_body_item][robot.api.interfaces.ListenerV3.end_body_item].

        New in Robot Framework 7.0.
        """
        self.end_body_item(data, result)

    def start_return(self, data: running.Return, result: result.Return):
        """Called when RETURN starts.

        The default implementation calls [start_body_item][robot.api.interfaces.ListenerV3.start_body_item].

        New in Robot Framework 7.0.
        """
        self.start_body_item(data, result)

    def end_return(self, data: running.Return, result: result.Return):
        """Called when RETURN ends.

        The default implementation calls [end_body_item][robot.api.interfaces.ListenerV3.end_body_item].

        New in Robot Framework 7.0.
        """
        self.end_body_item(data, result)

    def start_error(self, data: running.Error, result: result.Error):
        """Called when encountered invalid syntax starts.

        The default implementation calls [start_body_item][robot.api.interfaces.ListenerV3.start_body_item].

        New in Robot Framework 7.0.
        """
        self.start_body_item(data, result)

    def end_error(self, data: running.Error, result: result.Error):
        """Called when encountered invalid syntax ends.

        The default implementation calls [end_body_item][robot.api.interfaces.ListenerV3.end_body_item].

        New in Robot Framework 7.0.
        """
        self.end_body_item(data, result)

    def start_body_item(self, data, result):
        """Called by default when a keyword or a control structure starts.

        New in Robot Framework 7.0.
        """

    def end_body_item(self, data, result):
        """Called by default when a keyword or a control structure ends.

        New in Robot Framework 7.0.
        """

    def log_message(self, message: result.Message):
        """Called when a normal log messages are emitted.

        The messages are typically logged by keywords, but also the framework
        itself logs some messages. These messages end up to output.xml and
        log.html.
        """

    def message(self, message: result.Message):
        """Called when framework's internal messages are emitted.

        Only logged by the framework itself. These messages end up to the syslog
        if it is enabled.
        """

    def library_import(self, library: running.TestLibrary, importer: running.Import):
        """Called after a library has been imported.

        `library` represents the imported library. It can be inspected and
        also modified. `importer` contains information about the location where
        the library was imported.

        New in Robot Framework 7.1.
        """

    def resource_import(self, resource: running.ResourceFile, importer: running.Import):
        """Called after a resource file has been imported.

        `resource` represents the imported resource file. It can be inspected and
        also modified. `importer` contains information about the location where
        the resource was imported.

        New in Robot Framework 7.1.
        """

    def variables_import(self, attrs: dict, importer: running.Import):
        """Called after a variable file has been imported.

        `attrs` contains information about the imported variable file. It can be
        inspected, but modifications to it have no effect. `importer` contains
        information about the location where the variable file was imported.

        New in Robot Framework 7.1. This method will be changed in the future
        so that the `attrs` dictionary is replaced with an object representing
        the imported variable file.
        """

    def result_file(self, kind: ResultFile, path: Path):
        """Called, by default, when a result file like output or log is ready.

        Args:
            kind: The result file type.
            path: An absolute path to the result file.

        Not called if a more specific result file related method like
        [output_file][robot.api.interfaces.ListenerV3.output_file] or [log_file][robot.api.interfaces.ListenerV3.log_file] has been implemented or
        when creating a result file is disabled.

        New in Robot Framework 7.5.
        """

    def output_file(self, path: "Path | None"):
        """Called when the output file is ready.

        Args:
            path: An absolute path to the output file or
                `None` if creating the output file is disabled.

        Starting from Robot Framework 7.5, the default implementation calls
        [result_file][robot.api.interfaces.ListenerV3.result_file] if creating the output file is not disabled.
        """
        if path is not None:
            self.result_file("OUTPUT", path)

    def log_file(self, path: Path):
        """Called when the log file is ready.

        Args:
            path: An absolute path to the log file.

        Not called if creating the log file is disabled.

        Starting from Robot Framework 7.5, the default implementation calls
        [result_file][robot.api.interfaces.ListenerV3.result_file].
        """
        self.result_file("LOG", path)

    def report_file(self, path: Path):
        """Called when the report file is ready.

        Args:
            path: An absolute path to the report file.

        Not called if creating the report file is disabled.

        Starting from Robot Framework 7.5, the default implementation calls
        [result_file][robot.api.interfaces.ListenerV3.result_file].
        """
        self.result_file("REPORT", path)

    def xunit_file(self, path: Path):
        """Called when the xunit compatible output file is ready.

        Args:
            path: An absolute path to the xunit file.

        Only called if creating the xunit file is enabled.

        Starting from Robot Framework 7.5, the default implementation calls
        [result_file][robot.api.interfaces.ListenerV3.result_file].
        """
        self.result_file("XUNIT", path)

    def debug_file(self, path: Path):
        """Called when the debug file is ready.

        Args:
            path: An absolute path to the debug file.

        Only called if creating the debug file is enabled.

        Starting from Robot Framework 7.5, the default implementation calls
        [result_file][robot.api.interfaces.ListenerV3.result_file].
        """
        self.result_file("DEBUG", path)

    def close(self):
        """Called when the whole execution ends.

        With library listeners called when the library goes out of scope.
        """


class Parser(ABC):
    """Optional base class for custom parsers.

    Parsers do not need to explicitly extend this class and in simple cases
    it is possible to implement them as modules. Regardless how a parser is
    implemented, it must have [extension][robot.api.interfaces.Parser.extension] attribute and [parse][robot.api.interfaces.Parser.parse]
    method. The [parse_init][robot.api.interfaces.Parser.parse_init] method is optional and only needed if
    a parser supports parsing suite initialization files.

    The mandatory [extension][robot.api.interfaces.Parser.extension] attribute specifies what file extension or
    extensions a parser supports. It can be set either as a class or instance
    attribute, and it can be either a string or a sequence of strings. The
    attribute can also be named `EXTENSION`, which typically works better
    when a parser is implemented as a module.

    Example:

    ```python
    from pathlib import Path
    from robot.api import TestSuite
    from robot.api.interfaces import Parser, TestDefaults


    class ExampleParser(Parser):
        extension = '.example'

        def parse(self, source: Path, defaults: TestDefaults) -> TestSuite:
            suite = TestSuite(TestSuite.name_from_source(source), source=source)
            # parse the source file and add tests to the created suite
            return suite
    ```

    The support for custom parsers is new in Robot Framework 6.1.
    """

    extension: "str | Sequence[str]"

    @abstractmethod
    def parse(self, source: Path, defaults: TestDefaults) -> TestSuite:
        """Mandatory method for parsing suite files.

        Args:
            source: Path to the file to parse.
            defaults: Default values set for test in init files.

        The `defaults` argument is optional. It is possible to implement
        this method also so that it accepts only `source`.
        """
        raise NotImplementedError

    def parse_init(self, source: Path, defaults: TestDefaults) -> TestSuite:
        """Optional method for parsing suite initialization files.

        Args:
            source: Path to the file to parse.
            defaults: Default values to be used with tests in child suites.

        The `defaults` argument is optional. It is possible to implement
        this method also so that it accepts only `source`.

        If this method is not implemented, possible initialization files cause
        an error.
        """
        raise NotImplementedError
