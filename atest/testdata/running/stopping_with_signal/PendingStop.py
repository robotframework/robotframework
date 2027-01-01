import signal


class PendingStop:
    ROBOT_LISTENER_API_VERSION = 3

    def __init__(self, boundary, signum):
        self.boundary = boundary
        self.signum = getattr(signal, signum)
        self.sent = False

    def start_test(self, data, result):
        if self.boundary == "test" and data.name == "First":
            self._send_signal()

    def start_keyword(self, data, result):
        if (self.boundary, data.name) in (("keyword", "Nested"), ("final", "Log")):
            self._send_signal()

    def _send_signal(self):
        if not self.sent:
            self.sent = True
            signal.raise_signal(self.signum)
