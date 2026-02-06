import logging
import sys

from .config import LOG_FORMAT, LOG_LEVEL
from .ui import CalculatorUI


def main():
    # Setup logging
    logging.basicConfig(level=LOG_LEVEL, format=LOG_FORMAT)
    logger = logging.getLogger(__name__)

    try:
        logger.info("Starting Calculator App")
        app = CalculatorUI()
        app.run()
    except Exception as e:
        logger.error(f"Application failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
