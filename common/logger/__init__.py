import logging

from common.logger.formatter import CustomFormatter

logger = logging.getLogger("GitHubFarm")
logger.setLevel(logging.DEBUG)
ch = logging.StreamHandler()
ch.setLevel(logging.DEBUG)
ch.setFormatter(CustomFormatter())
logger.addHandler(ch)
