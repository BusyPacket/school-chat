import os, time, uuid, toml

from loguru import logger
from flask import *
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_login.utils import user_logged_in

LOG_PATH = './log/'
if not os.path.exists(LOG_PATH):
    os.mkdir(LOG_PATH)

log_file = logger.add('./log/{time}.log', rotation='00:00')

class User(UserMixin):
    def __init__(self, id, username, password, state, latest_login_time, groups, uid):
        self.id = id
        self.username = username
        self.password = password
        self.state = state
        self.latest_login_time = latest_login_time
        self.groups = groups
        self.uid = uid

    def is_active(self):
        return self.state == 1

    def set_active(self, value):
        self.state = 1 if value else 0

# 文件名处理
def make_file_name(fileExtension, timestamp):
    unique_id = str(uuid.uuid4())
    unique_file_name = f"{timestamp}_{unique_id}.{fileExtension}"
    return unique_file_name

# 获取时间戳
def get_timestamp():
    return int(time.time())

# 文件大小单位换算
def get_file_size(file_path):
    file_size = os.path.getsize(file_path)
    units = ['bytes', 'KB', 'MB', 'GB', 'TB']
    unit_index = 0
    while file_size > 1024 and unit_index < len(units) - 1:
        file_size /= 1024
        unit_index += 1

    return f"{file_size:.2f} {units[unit_index]}"


def get_file_size_int(file_path):
    return os.path.getsize(file_path)


def init_user_disk(uid):
    user_disk = {
        "disk_usage": 0,
        "disk-max": 1073744792
    }
    user_disk_path = './data/private_disk/' + uid + '/' + uid + '_config.toml'
    if not os.path.exists(user_disk_path):
        with open(user_disk_path, 'w') as f:
            toml.dump(user_disk, f)


def user_disk_usage_add(uid, size):
    path = './data/private_disk/' + uid + '/' + uid + '_config.toml'
    config = toml.load(path)
    config['disk_usage'] += size
    with open(path, 'w') as f:
        toml.dump(config, f)


def user_disk_usage_subtract(uid, size):
    path = './data/private_disk/' + uid + '/' + uid + '_config.toml'
    config = toml.load(path)
    config['disk_usage'] -= size
    with open(path, 'w') as f:
        toml.dump(config, f)
