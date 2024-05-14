import os, time, uuid, toml

from loguru import logger
from flask import *
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from functools import wraps

LOG_PATH = './log/'
if not os.path.exists(LOG_PATH):
    os.mkdir(LOG_PATH)

log_file = logger.add('./log/{time}.log', rotation='00:00', encoding="utf-8")

class User(UserMixin):
    def __init__(self, id, username, password, state, latest_login_time, groups, uid):
        self.id = id
        self.username = username
        self.password = password
        self.state = state
        self.latest_login_time = latest_login_time
        self.groups = groups
        self.uid = uid

# 账号封禁检查装饰器
def state_check_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.state == 0:
            logout_user()
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# 文件名处理
def make_file_name(fileExtension):
    unique_id = str(uuid.uuid4())
    unique_file_name = f"{unique_id}.{fileExtension}"
    return unique_file_name

# 获取时间戳
def get_timestamp():
    return int(time.time())


# 如果ip前缀是两个130，并且第三段的范围在[1,9]内，则不允许第四段在[101,140]范围外的ip
def check_ip_range(ip):
    ip_range = [str(i) for i in range(1, 10)]
    ip_split = ip.split(".")
    if ip_split[0] == "130" and ip_split[1] == "130" and ip_split[2] in ip_range:
        num = int(ip_split[3])
        if num < 101 or num > 140:
            return False
    return True
    