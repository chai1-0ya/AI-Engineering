import json
import logging
from datetime import datetime


class JSONFormatter(logging.Formatter):
    """Convert logging records into JSON strings."""

    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
        }

        return json.dumps(log_data)


logger = logging.getLogger("ai_engineering")
logger.setLevel(logging.DEBUG)

handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())

logger.addHandler(handler)

logger.debug("This is a debug message")
logger.info("Application started")
logger.warning("Configuration value missing")
logger.error("File processing failed")
logger.critical("Application cannot continue")
