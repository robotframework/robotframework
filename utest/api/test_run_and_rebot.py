import glob
import logging
import signal
import sys
import tempfile
import threading
import time
import unittest
from io import StringIO
from os import chdir, getenv
from os.path import abspath, curdir, dirname, exists, join

from resources.Listener import Listener
from resources.runningtestcase import RunningTestCase

from robot import rebot, rebot_cli, run, run_cli
from robot.model import SuiteVisitor
from robot.running import namespace
from robot.utils.asserts import assert_equal, assert_raises, assert_true

ROOT = dirname(dirname(dirname(abspath(__file__))))
TEMP = getenv("TEMPDIR", tempfile.gettempdir())
OUTPUT_PATH = join(TEMP, "output.xml")
REPORT_PATH = join(TEMP, "report.html")
LOG_PATH = join(TEMP, "log.html")
LOG = f"Log:     {LOG_PATH}"


def run_without_outputs(*args, **kwargs):
    options = {"output": "NONE", "log": "NoNe", "report": None}
    options.update(kwargs)
    return run(*args, **options)


def assert_signal_handler_equal(signum, expected):
    sig = signal.getsignal(signum)
    assert_equal(sig, expected)


class StreamWithOnlyWriteAndFlush:

    def __init__(self):
        self._buffer = []

    def write(self, msg):
        self._buffer.append(msg)

    def flush(self):
        pass

    def getvalue(self):
        return "".join(self._buffer)


class TestRun(RunningTestCase):
    data = join(ROOT, "atest", "testdata", "misc", "pass_and_fail.robot")
    warn = join(ROOT, "atest", "testdata", "misc", "warnings_and_errors.robot")
    async_ = join(ROOT, "atest", "testdata", "misc", "async.robot")
    nonex = join(TEMP, "non-existing-file-this-is.robot")
    remove_files = [LOG_PATH, REPORT_PATH, OUTPUT_PATH]

    def test_run_once(self):
        assert_equal(run(self.data, outputdir=TEMP, report="none"), 1)
        self._assert_outputs([("Pass And Fail", 2), (LOG, 1), ("Report:", 0)])
        assert exists(LOG_PATH)

    def test_run_multiple_times(self):
        assert_equal(run_without_outputs(self.data), 1)
        assert_equal(run_without_outputs(self.data, name="New Name"), 1)
        self._assert_outputs([("Pass And Fail", 2), ("New Name", 2), (LOG, 0)])

    def test_execution_error_is_reset_between_runs(self):
        passing = join(ROOT, "atest", "testdata", "misc", "normal.robot")
        listener = join(ROOT, "atest", "testdata", "cli", "error", "EndTestError.py")
        assert_equal(
            run_without_outputs(passing, listener=listener, exitonerror=True), 1
        )
        assert_equal(run_without_outputs(passing, exitonerror=True), 0)

    def test_run_fail(self):
        assert_equal(run(self.data, outputdir=TEMP), 1)
        self._assert_outputs(stdout=[("Pass And Fail", 2), (LOG, 1)])

    def test_run_error(self):
        assert_equal(run(self.nonex), 252)
        self._assert_outputs(stderr=[("[ ERROR ]", 1), (self.nonex, 1), ("--help", 1)])

    def test_async(self):
        assert_equal(run(self.async_, outputdir=TEMP, report=None), 0)
        self._assert_outputs([("Async", 2), (LOG, 1), ("Report:", 0)])
        assert exists(LOG_PATH)

    def test_async_multiple_times(self):
        assert_equal(run_without_outputs(self.async_), 0)
        assert_equal(run_without_outputs(self.async_, name="New Name"), 0)
        self._assert_outputs([("Async", 2), ("New Name", 2), (LOG, 0)])

    def test_custom_stdout(self):
        stdout = StringIO()
        assert_equal(run_without_outputs(self.data, stdout=stdout), 1)
        self._assert_output(
            stdout, [("Pass And Fail", 2), ("Output:", 1), ("Log:", 0), ("Report:", 0)]
        )
        self._assert_outputs()

    def test_custom_stderr(self):
        stderr = StringIO()
        assert_equal(run_without_outputs(self.warn, dotted=True, stderr=stderr), 0)
        self._assert_output(stderr, [("[ WARN ]", 4), ("[ ERROR ]", 2)])
        self._assert_outputs(
            [("Warnings And Errors", 2), ("Output:", 1), ("Log:", 0), ("Report:", 0)]
        )

    def test_custom_stdout_and_stderr_with_minimal_implementation(self):
        output = StreamWithOnlyWriteAndFlush()
        assert_equal(run_without_outputs(self.warn, stdout=output, stderr=output), 0)
        expected = [
            ("[ WARN ]", 4),
            ("[ ERROR ]", 2),
            ("Warnings And Errors", 3),
            ("Output:", 1),
            ("Log:", 0),
            ("Report:", 0),
        ]
        self._assert_output(output, expected)
        self._assert_outputs()

    def test_multi_options_as_single_string(self):
        rc = run_without_outputs(
            self.data, include="?a??", skip="pass", skiponfailure="fail"
        )
        assert_equal(rc, 0)
        self._assert_outputs([("2 tests, 0 passed, 0 failed, 2 skipped", 1)])

    def test_multi_options_as_tuples(self):
        rc = run_without_outputs(
            self.data,
            exclude=("fail",),
            skip=("pass",),
            skiponfailure=("xxx", "yyy"),
        )
        assert_equal(rc, 0)
        self._assert_outputs([("FAIL", 0)])
        self._assert_outputs([("1 test, 0 passed, 0 failed, 1 skipped", 1)])

    def test_listener_gets_notification_about_log_report_and_output(self):
        listener = join(ROOT, "utest", "resources", "Listener.py")
        rc = run(
            self.data,
            output=OUTPUT_PATH,
            report=REPORT_PATH,
            log=LOG_PATH,
            listener=listener,
        )
        assert_equal(rc, 1)
        self._assert_outputs(
            stdout=[
                (f"[output {OUTPUT_PATH}]", 1),
                (f"[report {REPORT_PATH}]", 1),
                (f"[log {LOG_PATH}]", 1),
                ("[listener close]", 1),
            ]
        )

    def test_pass_listener_as_instance(self):
        assert_equal(run_without_outputs(self.data, listener=Listener(1)), 1)
        self._assert_outputs([("[from listener 1]", 1)])

    def test_pass_listener_as_string(self):
        module_file = join(ROOT, "utest", "resources", "Listener.py")
        assert_equal(run_without_outputs(self.data, listener=module_file + ":1"), 1)
        self._assert_outputs([("[from listener 1]", 1)])

    def test_pass_listener_as_list(self):
        module_file = join(ROOT, "utest", "resources", "Listener.py")
        rc = run_without_outputs(self.data, listener=[module_file + ":1", Listener(2)])
        assert_equal(rc, 1)
        self._assert_outputs([("[from listener 1]", 1), ("[from listener 2]", 1)])

    def test_pre_run_modifier_as_instance(self):
        class Modifier(SuiteVisitor):
            def start_suite(self, suite):
                suite.tests = [t for t in suite.tests if t.tags.match("pass")]

        assert_equal(run_without_outputs(self.data, prerunmodifier=Modifier()), 0)
        self._assert_outputs([("Pass       ", 1), ("Fail :: FAIL", 0)])

    def test_pre_rebot_modifier_as_instance(self):
        class Modifier(SuiteVisitor):
            def __init__(self):
                self.tests = []

            def visit_test(self, test):
                self.tests.append(test.name)

        modifier = Modifier()
        rc = run(self.data, outputdir=TEMP, log=LOG_PATH, prerebotmodifier=modifier)
        assert_equal(rc, 1)
        assert_equal(modifier.tests, ["Pass", "Fail"])
        self._assert_outputs([("Pass       ", 1), ("Fail :: FAIL", 1)])

    def test_invalid_modifier(self):
        assert_equal(run_without_outputs(self.data, prerunmodifier=42), 1)
        error = "[ ERROR ] Executing model modifier 'integer' failed: AttributeError: "
        self._assert_outputs(
            stdout=[("Pass       ", 1), ("Fail :: FAIL", 1)],
            stderr=[(error, 1)],
        )

    def test_invalid_option_value(self):
        stderr = StringIO()
        assert_equal(run(self.data, loglevel="INV", stderr=stderr), 252)
        error = (
            "[ ERROR ] Invalid value for option '--loglevel': Invalid log level 'INV'."
        )
        self._assert_output(stderr, [(error, 1)])
        self._assert_outputs()

    def test_invalid_option(self):
        stderr = StringIO()
        assert_equal(run(self.data, invalid=True, stderr=stderr), 252)
        self._assert_output(stderr, [("[ ERROR ] Invalid option 'invalid'.", 1)])
        self._assert_outputs()

    def test_run_cli_system_exits_by_default(self):
        exit = assert_raises(SystemExit, run_cli, ["-d", TEMP, self.data])
        assert_equal(exit.code, 1)

    def test_run_cli_optionally_returns_rc(self):
        rc = run_cli(["-d", TEMP, self.data], exit=False)
        assert_equal(rc, 1)


class TestRebot(RunningTestCase):
    data = join(ROOT, "atest", "testdata", "rebot", "created_normal.xml")
    nonex = join(TEMP, "non-existing-file-this-is.xml")
    remove_files = [LOG_PATH, REPORT_PATH]

    def test_run_once(self):
        assert_equal(rebot(self.data, outputdir=TEMP, report="NONE"), 1)
        self._assert_outputs([(LOG, 1), ("Report:", 0)])
        assert exists(LOG_PATH)

    def test_run_multiple_times(self):
        assert_equal(rebot(self.data, outputdir=TEMP), 1)
        assert_equal(rebot(self.data, outputdir=TEMP, name="New Name"), 1)
        self._assert_outputs([(LOG, 2)])

    def test_run_fails(self):
        assert_equal(rebot(self.nonex), 252)
        assert_equal(rebot(self.data, outputdir=TEMP), 1)
        self._assert_outputs(
            stdout=[(LOG, 1)],
            stderr=[("[ ERROR ]", 1), (self.nonex, (1, 2)), ("--help", 1)],
        )

    def test_custom_stdout(self):
        stdout = StringIO()
        assert_equal(rebot(self.data, report="None", stdout=stdout, outputdir=TEMP), 1)
        self._assert_output(stdout, [("Log:", 1), ("Report:", 0)])
        self._assert_outputs()

    def test_custom_stdout_and_stderr_with_minimal_implementation(self):
        output = StreamWithOnlyWriteAndFlush()
        rc = rebot(self.data, log="NONE", report="NONE", stdout=output, stderr=output)
        assert_equal(rc, 252)
        rc = rebot(
            self.data, report="NONE", stdout=output, stderr=output, outputdir=TEMP
        )
        assert_equal(rc, 1)
        expected = [
            ("[ ERROR ] No outputs created", 1),
            ("--help", 1),
            ("Log:", 1),
            ("Report:", 0),
        ]
        self._assert_output(output, expected)
        self._assert_outputs()

    def test_pre_rebot_modifier_as_instance(self):
        class Modifier(SuiteVisitor):
            def __init__(self):
                self.tests = []

            def visit_test(self, test):
                self.tests.append(test.name)
                test.status = "FAIL"

        modifier = Modifier()
        assert_equal(rebot(self.data, outputdir=TEMP, prerebotmodifier=modifier), 3)
        assert_equal(modifier.tests, ["Test 1.1", "Test 1.2", "Test 2.1"])

    def test_invalid_option_value(self):
        stderr = StringIO()
        assert_equal(rebot(self.data, loglevel="INFO:INV", stderr=stderr), 252)
        error = (
            "[ ERROR ] Invalid value for option '--loglevel': Invalid log level 'INV'."
        )
        self._assert_output(stderr, [(error, 1)])
        self._assert_outputs()

    def test_invalid_option(self):
        stderr = StringIO()
        assert_equal(rebot(self.data, inv=True, stderr=stderr, bad=-1), 252)
        self._assert_output(stderr, [("[ ERROR ] Invalid options 'inv' and 'bad'.", 1)])
        self._assert_outputs()

    def test_rebot_cli_system_exits_by_default(self):
        exit = assert_raises(SystemExit, rebot_cli, ["-d", TEMP, self.data])
        assert_equal(exit.code, 1)

    def test_rebot_cli_optionally_returns_rc(self):
        rc = rebot_cli(["-d", TEMP, self.data], exit=False)
        assert_equal(rc, 1)


class TestStateBetweenTestRuns(RunningTestCase):
    data = join(ROOT, "atest", "testdata", "misc", "normal.robot")

    def test_importer_caches_are_cleared_between_runs(self):
        self._run(self.data)
        lib = self._import_library()
        res = self._import_resource()
        self._run(self.data)
        assert_true(lib is not self._import_library())
        assert_true(res is not self._import_resource())

    def _run(self, data, rc=None, **config):
        self._clear_outputs()
        returned_rc = run_without_outputs(data, outputdir=TEMP, **config)
        if rc is not None:
            assert_equal(returned_rc, rc)

    def _import_library(self):
        return namespace.IMPORTER.import_library("BuiltIn", None, None, None)

    def _import_resource(self):
        resource = join(ROOT, "atest", "testdata", "core", "resources.robot")
        return namespace.IMPORTER.import_resource(resource)

    def test_clear_namespace_between_runs(self):
        data = join(
            ROOT, "atest", "testdata", "variables", "commandline_variables.robot"
        )
        self._run(data, test=["NormalText"], variable=["NormalText:Hello"], rc=0)
        self._run(data, test=["NormalText"], rc=1)

    def test_reset_logging_conf(self):
        assert_equal(logging.getLogger().handlers, [])
        assert_equal(logging.raiseExceptions, 1)
        self._run(join(ROOT, "atest", "testdata", "misc", "normal.robot"))
        assert_equal(logging.getLogger().handlers, [])
        assert_equal(logging.raiseExceptions, 1)

    def test_listener_unregistration(self):
        listener = join(ROOT, "utest", "resources", "Listener.py")
        self._run(self.data, listener=listener + ":1", rc=0)
        self._assert_outputs([("[from listener 1]", 1), ("[listener close]", 1)])
        self._run(self.data, rc=0)
        self._assert_outputs([("[from listener 1]", 0), ("[listener close]", 0)])

    def test_rerunfailed_is_not_persistent(self):
        # https://github.com/robotframework/robotframework/issues/2437
        data = join(ROOT, "atest", "testdata", "misc", "pass_and_fail.robot")
        self._run(data, output=OUTPUT_PATH, rc=1)
        self._run(data, rerunfailed=OUTPUT_PATH, rc=1)
        self._run(self.data, output=OUTPUT_PATH, rc=0)
        assert_equal(rebot(OUTPUT_PATH, log=LOG_PATH, report=None), 0)


class TestTimestampOutputs(RunningTestCase):
    output = join(TEMP, "output-ts-*.xml")
    report = join(TEMP, "report-ts-*.html")
    log = join(TEMP, "log-ts-*.html")
    remove_files = [output, report, log]

    def test_different_timestamps_when_run_multiple_times(self):
        self.run_tests()
        (output1,) = self.find_results(self.output, 1)
        (report1,) = self.find_results(self.report, 1)
        (log1,) = self.find_results(self.log, 1)
        self.wait_until_next_second()
        self.run_tests()
        output2, _ = self.find_results(self.output, 2)
        report2, _ = self.find_results(self.report, 2)
        log2, _ = self.find_results(self.log, 2)
        assert_equal(output1, output2)
        assert_equal(report1, report2)
        assert_equal(log1, log2)

    def run_tests(self):
        data = join(ROOT, "atest", "testdata", "misc", "pass_and_fail.robot")
        assert_equal(
            run(
                data,
                timestampoutputs=True,
                outputdir=TEMP,
                output="output-ts.xml",
                report="report-ts.html",
                log="log-ts",
            ),
            1,
        )

    def find_results(self, pattern, expected):
        matches = glob.glob(pattern)
        assert_equal(len(matches), expected)
        return sorted(matches)

    def wait_until_next_second(self):
        start = time.localtime()[5]
        while time.localtime()[5] == start:
            time.sleep(0.01)


class TestSignalHandlers(unittest.TestCase):
    data = join(ROOT, "atest", "testdata", "misc", "pass_and_fail.robot")

    def test_original_signal_handlers_are_restored(self):
        orig_sigint = signal.getsignal(signal.SIGINT)
        orig_sigterm = signal.getsignal(signal.SIGTERM)
        my_sigterm = lambda signum, frame: None
        signal.signal(signal.SIGTERM, my_sigterm)
        try:
            run_without_outputs(self.data, stdout=StringIO())
            assert_signal_handler_equal(signal.SIGINT, orig_sigint)
            assert_signal_handler_equal(signal.SIGTERM, my_sigterm)
        finally:
            signal.signal(signal.SIGINT, orig_sigint)
            signal.signal(signal.SIGTERM, orig_sigterm)

    def test_dont_register_signal_handlers_when_run_on_thread(self):
        stream = StringIO()
        thread = threading.Thread(
            target=run_without_outputs,
            args=(self.data,),
            kwargs=dict(stdout=stream, stderr=stream),
        )
        thread.start()
        thread.join()
        output = stream.getvalue()
        assert_true("ERROR" not in output.upper(), f"Errors:\n{output}")


class TestRelativeImportsFromPythonpath(RunningTestCase):
    data = join(abspath(dirname(__file__)), "import_test.robot")

    def setUp(self):
        self._orig_path = abspath(curdir)
        chdir(ROOT)
        sys.path.append(join("atest", "testresources"))

    def tearDown(self):
        chdir(self._orig_path)
        sys.path.pop()

    def test_importing_library_from_pythonpath(self):
        errors = StringIO()
        run(self.data, outputdir=TEMP, stdout=StringIO(), stderr=errors)
        self._assert_output(errors, "")


class TestCustomConsole(RunningTestCase):
    data = join(ROOT, "atest", "testdata", "misc", "pass_and_fail.robot")
    remove_files = [OUTPUT_PATH, LOG_PATH, REPORT_PATH]

    def test_run_with_console_object(self):
        console = RecordingConsole()
        assert_equal(run_without_outputs(self.data, console=console), 1)
        methods = {name for name, _ in console.calls}
        assert_true("start_suite" in methods)
        assert_true("end_suite" in methods)
        assert_true("start_test" in methods)
        assert_true("end_test" in methods)
        assert_true("close" in methods)
        self._assert_outputs()

    def test_run_with_console_object_gets_result_file_notifications(self):
        console = RecordingConsole()
        assert_equal(
            run(
                self.data,
                output=OUTPUT_PATH,
                log=LOG_PATH,
                report=REPORT_PATH,
                console=console,
            ),
            1,
        )
        methods = {name for name, _ in console.calls}
        assert_true("output_file" in methods)
        assert_true("log_file" in methods)
        assert_true("report_file" in methods)


class RecordingConsole:
    def __init__(self):
        self.calls = []

    def start_suite(self, data, result):
        self.calls.append(("start_suite", data.name))

    def end_suite(self, data, result):
        self.calls.append(("end_suite", data.name))

    def start_test(self, data, result):
        self.calls.append(("start_test", data.name))

    def end_test(self, data, result):
        self.calls.append(("end_test", data.name))

    def output_file(self, path):
        self.calls.append(("output_file", str(path)))

    def log_file(self, path):
        self.calls.append(("log_file", str(path)))

    def report_file(self, path):
        self.calls.append(("report_file", str(path)))

    def close(self):
        self.calls.append(("close", None))


class TestRebotCustomConsole(RunningTestCase):
    data = join(ROOT, "atest", "testdata", "rebot", "created_normal.xml")
    remove_files = [OUTPUT_PATH, LOG_PATH, REPORT_PATH]

    def test_rebot_with_console_object(self):
        console = RecordingConsole()
        assert_equal(
            rebot(
                self.data,
                output=OUTPUT_PATH,
                log=LOG_PATH,
                report=REPORT_PATH,
                console=console,
            ),
            1,
        )
        methods = {name for name, _ in console.calls}
        assert_true("output_file" in methods)
        assert_true("log_file" in methods)
        assert_true("report_file" in methods)
        assert_true("close" in methods)
        # Rebot doesn't run tests, so no execution events.
        assert_true("start_suite" not in methods)
        assert_true("end_test" not in methods)


if __name__ == "__main__":
    unittest.main()
