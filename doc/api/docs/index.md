# Robot Framework API documentation

This documentation describes the public API of [Robot Framework][]. Installation,
basic usage and wealth of other topics are covered by the
[Robot Framework User Guide][].

If you have questions related to the APIs, you can ask them on
Robot Framework [Slack][] or [Forum][]. If you encounter bugs, please
[submit an issue][].

## Entry points

Command line entry points are implemented as Python modules and they also
provide programmatic APIs. Following entry points exist:

- [robot.run][] entry point for executing tests.
- [robot.rebot][] entry point for post-processing outputs (Rebot).
- [robot.libdoc][] entry point for Libdoc tool.
- [robot.testdoc][] entry point for Testdoc tool.

See [built-in tool documentation][] for more details about Rebot, Libdoc,
and Testdoc tools.

## Public API

The stable public API is exposed via the [robot.api][] package.

## All packages

All `robot` packages are listed in the navigation. Typically you should not
need to import anything from them directly, but the above public APIs may
return objects implemented in them.

[Robot Framework]: https://robotframework.org
[Robot Framework User Guide]: https://robotframework.org/robotframework/#user-guide
[Slack]: https://slack.robotframework.org
[Forum]: https://forum.robotframework.org
[submit an issue]: https://issues.robotframework.org
[built-in tool documentation]: https://robotframework.org/robotframework/#built-in-tools
