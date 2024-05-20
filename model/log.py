import os
from loguru import logger

LOG_PATH = './log/'

if not os.path.exists(LOG_PATH):
    os.mkdir(LOG_PATH)

log_file = logger.add('./log/{time}.log', rotation='00:00', encoding="utf-8")
