import logging
import os
import time

from logging_config import LOG_DAYS, LOGGING_CONFIG, ExpiringFileHandler


def test_rollover_drops_only_expired_logs(tmp_path):
    for name, days in (("log_01.01.2026_00-00-00.log", 15), ("bot.log.2026-01-01", 15),
                       ("log_02.01.2026_00-00-00.log", 13), ("notes.txt", 15)):
        (tmp_path / name).write_text("x")
        stamp = time.time() - days * 86400
        os.utime(tmp_path / name, (stamp, stamp))
    handler = ExpiringFileHandler(tmp_path / "bot.log", when="midnight", backupCount=LOG_DAYS)
    handler.emit(logging.makeLogRecord({"msg": "before"}))
    handler.doRollover()
    handler.emit(logging.makeLogRecord({"msg": "after"}))
    handler.close()
    left = {p.name for p in tmp_path.iterdir()}
    assert (tmp_path / "bot.log").read_text().strip() == "after"
    assert len(left) == 4
    assert {"bot.log", "notes.txt", "log_02.01.2026_00-00-00.log"} <= left


def test_file_handler_expires():
    handler = LOGGING_CONFIG["handlers"]["file"]
    assert handler["()"] is ExpiringFileHandler
    assert (handler["when"], handler["backupCount"]) == ("midnight", 14)
