from .utils import *
from .db_mgr import DBManager
import hashlib

def change_username(username, new_username):
    if new_username == '':
        return "用户名不能为空"
    else:
        db = DBManager()
        if db.query_user_data('userinfo', 'username', new_username):
            db.close_connection()
            return "用户名已存在"
        else:
            db.update_user_data('userinfo', 'username', username, 'username', new_username)
            db.close_connection()
            return "修改成功，刷新页面获取新用户名"

def change_password(username, old_passowrd, new_passowrd, new_passowrd_again):
    old_passowrd = hashlib.sha256(old_passowrd.encode()).hexdigest()
    new_passowrd = hashlib.sha256(new_passowrd.encode()).hexdigest()
    new_passowrd_again = hashlib.sha256(new_passowrd_again.encode()).hexdigest()

    if old_passowrd == '' or new_passowrd =='' or new_passowrd_again == '':
        return "三个密码是必填项"
    elif new_passowrd != new_passowrd_again:
        return "输入的新密码不一致"
    elif old_passowrd == new_passowrd:
        return "新密码与旧密码不能相同"
    else:
        db = DBManager()
        userinfo = db.query_user_data('userinfo', 'username', username)
        if old_passowrd != userinfo['password']:
            db.close_connection()
            return "旧密码不对"
        else:
            db.update_user_data('userinfo', 'username', username, 'password', new_passowrd)
            db.close_connection()
            return "更改成功！"

def submit_work_order(username, issue):  
    if issue == '':
        return "反馈不能为空"
    else:
        db = DBManager()
        db.insert_data('issue_list', (username, int(time.time()), issue))
        db.close_connection()
        return "反馈提交成功，后端真的接收了数据"