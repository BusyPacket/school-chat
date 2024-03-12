import os
import time

from flask import *
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_login.utils import user_logged_in
import uuid


# 图片目录处理
current_dir = os.path.dirname(os.path.abspath(__file__))  # 获取当前 Python 程序文件的目录
parent_dir = os.path.dirname(current_dir)  # 获取当前目录的上一级目录
upload_folder = os.path.join(parent_dir, 'static', 'img', 'chat_img')  # 设置上传文件夹的相对路径
os.makedirs(upload_folder, exist_ok=True)  # 确保上传路径存在，如果不存在则创建


class User(UserMixin):
    def __init__(self, id, username, password, state, group):
        self.id = id
        self.username = username
        self.password = password
        self.state = state
        self.group = group

    def is_active(self):
        return self.state == 1

    def set_active(self, value):
        self.state = 1 if value else 0

# 文件名处理
def make_file_name(fileExtension, timestamp):
    unique_id = str(uuid.uuid4())
    unique_file_name = f"{timestamp}_{unique_id}.{fileExtension}"
    return unique_file_name

# 时间戳
def get_timestamp():
    return int(time.time())
