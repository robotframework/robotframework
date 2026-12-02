import unittest

from robot.utils.asserts import assert_equal
from robot.utils.encoding import (
    _get_python_io_encoding, console_decode, console_encode, CONSOLE_ENCODING
)

UNICODE = "hyvä"
ENCODED = UNICODE.encode(CONSOLE_ENCODING)


class TestConsoleDecode(unittest.TestCase):

    def test_decode(self):
        assert_equal(console_decode(ENCODED), UNICODE)

    def test_unicode_is_returned_as_is(self):
        assert_equal(console_decode(UNICODE), UNICODE)


class TestConsoleEncode(unittest.TestCase):

    def test_unicode_is_returned_as_is_by_default(self):
        assert_equal(console_encode(UNICODE), UNICODE)

    def test_force_encoding(self):
        assert_equal(console_encode(UNICODE, "UTF-8", force=True), b"hyv\xc3\xa4")

    def test_encoding_error(self):
        assert_equal(console_encode(UNICODE, "ASCII"), "hyv?")
        assert_equal(console_encode(UNICODE, "ASCII", force=True), b"hyv?")

    def test_non_string(self):
        assert_equal(console_encode(42), "42")


class TestPythonIOEncoding(unittest.TestCase):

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
