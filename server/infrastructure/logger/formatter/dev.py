import logging


class DevFormatter(logging.Formatter):
    def __init__(self):
        super().__init__(fmt="%(asctime)s | %(levelname)-8s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
