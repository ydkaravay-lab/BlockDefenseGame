import logging
def setup_logging():
    logging.basicConfig(
        filename="bot_flight.log",
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )