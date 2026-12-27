import logging
from pathlib import Path

# Create logs folder
Path("logs").mkdir(exist_ok=True)

# Configure logging
logging.basicConfig(
    filename="logs/enterprise_lims.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def log_info(message):
    logging.info(message)


def log_error(message):
    logging.exception(message)


def log_warning(message):
    logging.warning(message)