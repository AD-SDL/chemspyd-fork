import re
import pytest
import logging
import tempfile
from pathlib import Path

from chemspyd.utils.logging_utils import ConsoleStreamHandler, get_logger

from ..utils import file_handling


def test_console_stream_handler_emit_with_line_break(capsys: pytest.CaptureFixture):
    handler = ConsoleStreamHandler()
    record = logging.LogRecord("test_logger", logging.DEBUG, "pathname", 42, "Rachel Loves Toronto Blue Jays", None, None)
    handler.emit(record)
    captured = capsys.readouterr()
    assert captured.out == "Rachel Loves Toronto Blue Jays\n"


def test_console_stream_handler_emit_without_line_break(capsys: pytest.CaptureFixture):
    handler = ConsoleStreamHandler()
    record = logging.LogRecord("test_logger", logging.DEBUG, "pathname", 42, "Rachel Loves Toronto Blue Jays", None, None)
    setattr(record, "continue_line", True)
    handler.emit(record)
    captured = capsys.readouterr()
    assert captured.out == "Rachel Loves Toronto Blue Jays "


def test_console_stream_handler_emit_with_custom_format(capsys: pytest.CaptureFixture):
    handler = ConsoleStreamHandler()
    record = logging.LogRecord("test_logger", logging.DEBUG, "pathname", 42, "Rachel Loves Toronto Blue Jays", None, None)
    setattr(record, "format", True)
    handler.emit(record)
    captured = capsys.readouterr()
    assert captured.out == "Rachel Loves Toronto Blue Jays\n"


@file_handling
def test_get_logger_with_stdout_and_logfile(tmp_path: tempfile._TemporaryFileWrapper, capsys: pytest.CaptureFixture):
    log_file_path = Path(tmp_path.name)
    logger = get_logger(stdout=True, logfile=log_file_path)
    logger.info("Rachel Loves Toronto Blue Jays in logfile and stdout")
    captured = capsys.readouterr()
    assert re.match(r'^\d{2}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} - Rachel Loves Toronto Blue Jays in logfile and stdout\n', captured.out)
    assert re.match(r'^\d{2}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} - Rachel Loves Toronto Blue Jays in logfile and stdout', log_file_path.read_text().strip())


def test_get_logger_with_stdout_only(capsys: pytest.CaptureFixture):
    logger = get_logger(stdout=True, logfile=None)
    logger.info("Rachel Loves Toronto Blue Jays")
    captured = capsys.readouterr()
    assert re.match(r'^\d{2}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} - Rachel Loves Toronto Blue Jays\n', captured.out)


@file_handling
def test_get_logger_with_invalid_logfile(tmp_path: tempfile._TemporaryFileWrapper):
    invalid_log_file_path = Path(tmp_path.name) / "nonexistent_directory"
    with pytest.raises(NotADirectoryError):
        logger = get_logger(stdout=True, logfile=invalid_log_file_path)  # noqa: F841
