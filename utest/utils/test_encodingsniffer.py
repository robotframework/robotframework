import os
import sys
import unittest

from robot.utils import WINDOWS
from robot.utils.asserts import assert_equal, assert_not_none
from robot.utils.encodingsniffer import (
    _get_python_io_encoding, get_console_encoding, get_python_io_encoding
)


class StreamStub:

    def __init__(self, encoding, isatty=True):
        self.encoding = encoding
        self.isatty = lambda: isatty


class TestGetConsoleEncodingFromStandardStreams(unittest.TestCase):

    def setUp(self):
        self._orig_streams = sys.__stdout__, sys.__stderr__, sys.__stdin__

    def tearDown(self):
        sys.__stdout__, sys.__stderr__, sys.__stdin__ = self._orig_streams

    def test_valid_encoding(self):
        sys.__stdout__ = StreamStub("ASCII")
        assert_equal(get_console_encoding(), "ASCII")

    def test_invalid_encoding(self):
        sys.__stdout__ = StreamStub("invalid")
        sys.__stderr__ = StreamStub("ascII")
        assert_equal(get_console_encoding(), "ascII")

    def test_no_encoding(self):
        sys.__stdout__ = object()
        sys.__stderr__ = object()
        sys.__stdin__ = StreamStub("ascii")
        assert_equal(get_console_encoding(), "ascii")
        sys.__stdin__ = object()
        assert_not_none(get_console_encoding())

    def test_none_encoding(self):
        sys.__stdout__ = StreamStub(None)
        sys.__stderr__ = StreamStub(None)
        sys.__stdin__ = StreamStub("ascii")
        assert_equal(get_console_encoding(), "ascii")
        sys.__stdin__ = StreamStub(None)
        assert_not_none(get_console_encoding())

    def test_non_tty_streams_are_not_used(self):
        sys.__stdout__ = StreamStub("utf-8", isatty=False)
        sys.__stderr__ = StreamStub("latin-1", isatty=False)
        sys.__stdin__ = StreamStub("ascii")
        assert_equal(get_console_encoding(), "ascii")


# We don't look at streams on Windows. Our `isatty` doesn't consider StreamSub a tty.
if WINDOWS:
    del TestGetConsoleEncodingFromStandardStreams


class TestGetPythonIOEncoding(unittest.TestCase):

    def setUp(self):
        self._orig = os.environ.get("PYTHONIOENCODING")

    def tearDown(self):
        if self._orig is None:
            os.environ.pop("PYTHONIOENCODING", None)
        else:
            os.environ["PYTHONIOENCODING"] = self._orig

    def test_reads_environment_variable(self):
        os.environ["PYTHONIOENCODING"] = "ISO-8859-5:replace"
        assert_equal(get_python_io_encoding(), "ISO-8859-5")
        os.environ.pop("PYTHONIOENCODING")
        assert_equal(get_python_io_encoding(), None)

    def test_encoding(self):
        assert_equal(_get_python_io_encoding("UTF-8"), "UTF-8")
        assert_equal(_get_python_io_encoding("ISO-8859-5"), "ISO-8859-5")

    def test_encoding_with_errors_handler(self):
        assert_equal(_get_python_io_encoding("utf-8:surrogateescape"), "utf-8")
        assert_equal(_get_python_io_encoding("ISO-8859-5:replace"), "ISO-8859-5")
        assert_equal(_get_python_io_encoding(" latin-1 :strict"), "latin-1")

    def test_only_errors_handler(self):
        assert_equal(_get_python_io_encoding(":surrogateescape"), None)

    def test_not_set_or_empty(self):
        assert_equal(_get_python_io_encoding(None), None)
        assert_equal(_get_python_io_encoding(""), None)
        assert_equal(_get_python_io_encoding(":"), None)

    def test_invalid_encoding(self):
        assert_equal(_get_python_io_encoding("invalid"), None)
        assert_equal(_get_python_io_encoding("invalid:replace"), None)


if __name__ == "__main__":
    unittest.main()
