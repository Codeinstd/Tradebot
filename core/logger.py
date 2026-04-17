# core/logger.py
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from venv import logger

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

def get_logger(name: str):
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        fh = RotatingFileHandler(LOG_DIR / "system.log", maxBytes=5_000_000, backupCount=3)
        fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
        fh.setFormatter(fmt)
        logger.addHandler(fh)

    return logger

from core.logger import get_logger
log = get_logger("engine")

log.info("Engine started")

logger.info("Bot heartbeat: running")