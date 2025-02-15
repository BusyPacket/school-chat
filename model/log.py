import os
from loguru import logger

LOG_PATH = "./log"

if not os.path.exists(LOG_PATH):
    os.mkdir(LOG_PATH)

# retention=30 只保留 30 天内的日志，超出部分会自动删除
log_file = logger.add(
    os.path.join(LOG_PATH, "{time}.log"),
    rotation="00:00",
    retention=30,
    encoding="utf-8",
)

if len(os.listdir(LOG_PATH)) > 30:  # 只保留最近 30 个日志
    # 获取日志目录中的所有文件
    log_files = [
        os.path.join(LOG_PATH, f)
        for f in os.listdir(LOG_PATH)
        if os.path.isfile(os.path.join(LOG_PATH, f))
    ]

    # 按文件修改时间排序
    log_files.sort(key=lambda x: os.path.getmtime(x))

    # 删除多余的文件
    for old_log in log_files[:-30]:
        os.remove(old_log)
        logger.info(f"Deleted old log file: {old_log}")
