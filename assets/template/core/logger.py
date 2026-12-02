"""One consistent logger for the framework. pytest.ini's log_cli settings handle formatting."""
import logging


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    return logger
