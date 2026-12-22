import logging
import logging.config
import time
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path


class CenteredLevelFormatter(logging.Formatter):
    def format(self, record):
        record.levelname = record.levelname.center(8)
        return super().format(record)


class ExpiringFileHandler(TimedRotatingFileHandler):
    def getFilesToDelete(self):
        cutoff = time.time() - self.backupCount * 86400
        folder = Path(self.baseFilename).parent
        return [str(p) for p in folder.glob("*.log*") if p.stat().st_mtime < cutoff]


BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "bot.log"

# the privacy policy promises this limit
LOG_DAYS = 14

LOG_LEVEL = "DEBUG"

NOISY_LOGGERS = ["asyncio", "aiogram.event"]

LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "detailed": {
            "()": CenteredLevelFormatter,
            "format": "%(asctime)s %(levelname)s [%(name)s:%(lineno)d] %(message)s",
            "datefmt": "%Y-%m-%d %H:%M:%S",
        },
    },
    "handlers": {
        "file": {
            "()": ExpiringFileHandler,
            "level": LOG_LEVEL,
            "formatter": "detailed",
            "filename": str(LOG_FILE),
            "when": "midnight",
            "backupCount": LOG_DAYS,
            "encoding": "utf-8",
        },
        "console": {
            "class": "logging.StreamHandler",
            "level": "INFO",
            "formatter": "detailed",
            "stream": "ext://sys.stdout",
        },
    },
    "root": {
        "handlers": ["file", "console"],
        "level": LOG_LEVEL,
    },
}


def setup_logging():
    logging.config.dictConfig(LOGGING_CONFIG)
    for name in NOISY_LOGGERS:
        logging.getLogger(name).setLevel(logging.WARNING)
    return logging.getLogger()
