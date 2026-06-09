import logging
import json
import requests
import os
from datetime import datetime, timezone


class SeqHandler(logging.Handler):
    def __init__(self, seq_url: str):
        super().__init__()
        self.seq_url = seq_url.rstrip("/") + "/api/events/raw"

    def emit(self, record: logging.LogRecord):
        try:
            log_entry = {
                "Events": [{
                    "Timestamp": datetime.now(timezone.utc).isoformat(),
                    "Level": record.levelname,
                    "MessageTemplate": record.getMessage(),
                    "Properties": {
                        "logger": record.name,
                        "module": record.module,
                        "function": record.funcName,
                    }
                }]
            }
            requests.post(
                self.seq_url,
                json=log_entry,
                headers={"Content-Type": "application/json"},
                timeout=2
            )
        except Exception:
            pass


def setup_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)


    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
    logger.addHandler(console)


    seq_url = os.getenv("SEQ_URL", "http://localhost:5341")
    seq_handler = SeqHandler(seq_url)
    seq_handler.setLevel(logging.DEBUG)
    logger.addHandler(seq_handler)

    return logger