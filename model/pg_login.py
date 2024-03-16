from .utils import *
from .db_mgr import DBManager
import hashlib
def check_login(username, password):
    db = DBManager()
    if username == '' or password == '':
        msg = "账号和密码是必填项"
    else:
        userinfo = db.query_user_data('userinfo', 'username', username)
        sha256_password = hashlib.sha256(password.encode()).hexdigest()
        if not userinfo:
            msg = "用户名不存在"
        elif userinfo['state'] == 0:
            msg = "该用户已被管理员禁用"
        elif userinfo['password'] != sha256_password:
            msg = "密码错误"
        else:
            user = User(**userinfo)
            login_user(user)
            print(f"用户{username}登录成功")
            msg = "success" 
            db.update_user_data('userinfo', 'username', username, 'latest_login_time', get_timestamp())
    db.close_connection()
    return msg

def register(username, password, password_again):
    db = DBManager()
    if username == '' or password == '' or password_again == '':
        msg = "账号和密码是必填项"
    elif password != password_again:
        msg = "输入密码不一致"
    elif db.query_user_data('userinfo', 'username', username):
        msg = "用户名已存在"
    else:
        sha256_password = hashlib.sha256(password.encode()).hexdigest()
        db.insert_data('userinfo', (username, sha256_password, 1, '', 'everyone'))
        msg = "注册成功！请点击返回"
        print(f"用户{username}注册成功")
    
    db.close_connection()
    return msg