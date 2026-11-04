import logging

from app.core.logging import setup_logging


def test_setup_logging_does_not_add_duplicate_handlers():
    logger = logging.getLogger("sentinelgraph")

    setup_logging()

    initial_handler_count = len(logger.handlers)

    setup_logging()

    assert len(logger.handlers) == initial_handler_count
