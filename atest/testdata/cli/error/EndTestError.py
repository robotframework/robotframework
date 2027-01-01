from robot.api import logger


class EndTestError:
    ROBOT_LISTENER_API_VERSION = 3

    def __init__(self, level="ERROR"):
        self.level = level

    def end_test(self, data, result):
        if result.name == "Second One":
            if self.level == "WARN":
                logger.warn("Warning from the final end_test callback.")
            else:
                raise RuntimeError("Error from the final end_test callback.")
