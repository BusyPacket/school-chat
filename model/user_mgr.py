import hashlib
import uuid
import json
from flask import Blueprint, request, jsonify, Response
from flask_login import login_required, login_user, current_user

from model.decorator import state_check_required, check_access
from model.db_mgr import DBManager
from model.log import logger
from model.utils import User, get_timestamp, check_ip_range

app_user_mgr = Blueprint("app_user_mgr", __name__)

reg_ip_dict = {}


def check_username(username):
    username = username.strip()  # 去除用户名前后的空白字符
    return username


def check_len_username(username):
    return True if len(username) <= 15 else False


def change_group(groupsList):
    string = ""
    for i in groupsList:
        string = string + i + ","
    return string[:-1]


def check_login(username, password):
    username = check_username(username)
    db = DBManager()
    if username == "" or password == "":
        msg = "账号和密码是必填项"
    else:
        userinfo = db.query_user_data("userinfo", "username", username)
        sha256_password = hashlib.sha256(password.encode()).hexdigest()
        if not userinfo:
            msg = "用户名不存在"
        elif userinfo["state"] == 0:
            msg = "该用户已被管理员禁用"
        elif userinfo["password"] != sha256_password:
            msg = "密码错误"
        else:
            user = User(**userinfo)
            login_user(user)
            logger.info(f"用户{username}登录成功")
            msg = "success"
            db.update_user_data(
                "userinfo", "username", username, "latest_login_time", get_timestamp()
            )
    db.close_connection()
    return msg


def register(username, password, password_again, state, admin):
    ip = (
        request.headers.get("X-Forwarded-For")
        if request.headers.get("X-Forwarded-For")
        else request.remote_addr
    )
    now = get_timestamp()
    # 检查IP地址是否被锁定
    if (
        ip in reg_ip_dict
        and "lock_until" in reg_ip_dict[ip]
        and now < reg_ip_dict[ip]["lock_until"]
    ):
        return "您的ip地址已被锁定"

    # 检查IP地址范围是否符合要求
    if not check_ip_range(ip):
        return "您的ip地址不符合要求"

    username = check_username(username)

    db = DBManager()
    if username == "" or password == "" or password_again == "":
        msg = "账号和密码是必填项"
    elif password != password_again:
        msg = "输入密码不一致"
    elif not check_len_username(username):
        msg = "用户名最大15个字符"
    elif db.query_user_data("userinfo", "username", username):
        msg = "用户名已存在"
    else:
        # 检查IP地址在过去10分钟内是否已经创建了5个账户
        if (
            ip in reg_ip_dict and "timestamps" in reg_ip_dict[ip]
        ) and ip != "127.0.0.1":
            reg_ip_dict[ip]["timestamps"] = [
                t for t in reg_ip_dict[ip]["timestamps"] if now - t < 600
            ]
            if len(reg_ip_dict[ip]["timestamps"]) >= 5:
                # 如果已经创建了5个账户，锁定IP地址30分钟
                reg_ip_dict[ip]["lock_until"] = now + 1800
                db.close_connection()
                logger.warning(f"ip地址：{ip}因为短时间内尝试注册大量账户已被锁定")
                return "您的ip地址已被锁定"
        else:
            reg_ip_dict[ip] = {"timestamps": []}

        sha256_password = hashlib.sha256(password.encode()).hexdigest()
        if admin == "1":
            db.insert_data(
                "userinfo",
                (
                    username,
                    sha256_password,
                    state,
                    "",
                    "everyone,admins",
                    str(uuid.uuid4()),
                ),
            )
        elif admin == "0":
            db.insert_data(
                "userinfo",
                (username, sha256_password, state, "", "everyone", str(uuid.uuid4())),
            )
        else:
            logger.warning("在注册用户时遇到未知的admin类型")

        msg = "注册成功！请点击返回"
        logger.info(f"用户{username}注册成功")

        # 更新IP地址的创建账户操作
        reg_ip_dict[ip]["timestamps"].append(now)

    db.close_connection()
    return msg


def change_username(username, new_username):
    new_username = check_username(new_username)
    print(new_username + "1")
    if new_username == "":
        return "用户名不能为空"
    elif username == "root":
        return "root用户不能改名"
    else:
        db = DBManager()
        if db.query_user_data("userinfo", "username", new_username):
            db.close_connection()
            return "用户名已存在"
        else:
            db.update_user_data(
                "userinfo", "username", username, "username", new_username
            )
            db.close_connection()
            return "修改成功，刷新页面获取新用户名"


def change_password(username, old_passowrd, new_passowrd, new_passowrd_again):
    old_passowrd = hashlib.sha256(old_passowrd.encode()).hexdigest()
    new_passowrd = hashlib.sha256(new_passowrd.encode()).hexdigest()
    new_passowrd_again = hashlib.sha256(new_passowrd_again.encode()).hexdigest()

    if old_passowrd == "" or new_passowrd == "" or new_passowrd_again == "":
        return "三个密码是必填项"
    elif new_passowrd != new_passowrd_again:
        return "输入的新密码不一致"
    elif old_passowrd == new_passowrd:
        return "新密码与旧密码不能相同"
    else:
        db = DBManager()
        userinfo = db.query_user_data("userinfo", "username", username)
        if userinfo and old_passowrd != userinfo["password"]:
            db.close_connection()
            return "旧密码不对"
        else:
            db.update_user_data(
                "userinfo", "username", username, "password", new_passowrd
            )
            db.close_connection()
            return "更改成功！"


def submit_work_order(username, issue):
    if issue == "":
        return "反馈不能为空"
    else:
        db = DBManager()
        db.user_add_issue(username, get_timestamp(), issue)
        db.close_connection()
        return "反馈提交成功"


def manager_editUser(editType, inputData, userId):
    db = DBManager()
    userinfo = db.query_user_data("userinfo", "id", userId)
    msg = ""
    if userinfo:
        success = True
        if editType == "username" and db.query_user_data(
            "userinfo", "username", inputData
        ):
            msg = "用户名已存在"
            success = False
        elif editType == "password":
            inputData = hashlib.sha256(inputData.encode()).hexdigest()
        elif editType == "state":
            if userinfo["username"] == "root" and inputData == "0":
                msg = "root 用户不能被禁用！"
                success = False
            elif str(userinfo["state"]) == inputData:
                msg = "该账户的状态没有改变"
                success = False
        elif editType == "admin":
            if inputData == "1":
                if "admins" in userinfo["groups"]:
                    msg = "该用户本来就是管理员"
                    success = False
                else:
                    userinfo["groups"].append("admins")
                    inputData = change_group(userinfo["groups"])
                    editType = "groups"
            elif inputData == "0":
                if "admins" in userinfo["groups"]:
                    userinfo["groups"].remove("admins")
                    inputData = change_group(userinfo["groups"])
                    editType = "groups"
                else:
                    msg = "该用户本来就不是管理员"
                    success = False
            else:
                msg = "请输入0或1"
                success = False

        if success:
            db.update_user_data("userinfo", "id", userId, editType, inputData)
            msg = "修改成功"
    else:
        msg = "用户不存在"
    db.close_connection()
    return msg


def table_response(data):
    data = Response(json.dumps(data, sort_keys=False), mimetype="application/json")
    return data


# 登录注册模块
@app_user_mgr.route("/login/handle", methods=["POST"])
def login_handle():
    form_type = request.form["form_type"]
    if form_type == "form_login":
        username = request.form["login_username"]
        password = request.form["login_password"]

        result = check_login(username, password)
        return jsonify({"login_msg": result})

    elif form_type == "form_register":
        username = request.form["register_username"]
        password = request.form["register_password"]
        password_again = request.form["register_password_again"]

        result = register(username, password, password_again, "1", "0")
        return jsonify({"register_msg": result})

    else:
        logger.warning("客户端在登录页发送了未知的表单类型")
        return jsonify({"register_msg": "unknownType"})


# 个人中心模块
@app_user_mgr.route("/personal_center", methods=["POST"])
@login_required
@state_check_required
def personal_center():
    form_type = request.form["form_type"]
    username = current_user.username
    if form_type == "change_username":
        new_username = request.form["new_username"]

        result = change_username(username, new_username)
        return jsonify({"msg": result})

    elif form_type == "change_password":
        old_passowrd = request.form["old_passowrd"]
        new_passowrd = request.form["new_passowrd"]
        new_passowrd_again = request.form["new_passowrd_again"]

        result = change_password(
            username, old_passowrd, new_passowrd, new_passowrd_again
        )
        return jsonify({"msg": result})

    elif form_type == "submit_work_order":
        issue = request.form["issue"]

        result = submit_work_order(username, issue)
        return jsonify({"msg": result})

    else:
        logger.warning(f"用户{username}在个人中心发送了未知表单类型")
        return jsonify({"register_msg": "unknownType"})


# 用户管理
@app_user_mgr.route("/manager/user/<action>", methods=["POST"])
@login_required
@state_check_required
@check_access("admins")
def manager(action):
    if action == "query_list":
        start = int(request.form["start"])
        length = int(request.form["length"])
        db = DBManager()
        user_list = db.query_user_table(start, length)
        db.close_connection()
        return table_response(user_list)

    elif action == "query_list_last":
        length = int(request.form["length"])
        db = DBManager()
        user_list = db.query_user_table_last(length)
        db.close_connection()
        return table_response(user_list)

    elif action == "query_user":
        if request.form["username"] is not None:
            db = DBManager()
            userinfo = db.query_user_data(
                "userinfo", "username", request.form["username"]
            )
            db.close_connection()

            if userinfo is None:
                return {"msg": "该用户不存在"}
            userinfo.pop("password")
            return table_response(userinfo)

    elif action == "fuzzy_query_user":
        like_username = str(request.form["username"])
        start = request.form.get("start")
        length = request.form.get("length")
        if start is not None and length is not None:
            start = int(start)
            length = int(length)
        else:
            start = 0
            length = 10

        db = DBManager()
        result = db.fuzzy_query_user(like_username, start, length)
        db.close_connection()
        return table_response(result)

    elif action == "add_user":
        result = register(
            request.form["username"],
            request.form["password"],
            request.form["password-again"],
            request.form["state"],
            request.form["admin"],
        )
        return jsonify({"msg": result})

    elif action == "remove_user":
        db = DBManager()
        userinfo = db.query_user_data("userinfo", "id", request.form["user-id"])
        if userinfo:
            if userinfo["username"] == "root":
                msg = "root用户不能被删除！"
            else:
                msg = db.delete_data("userinfo", userinfo["id"])
        else:
            msg = "查无此人"
        db.close_connection()
        return jsonify({"msg": msg})

    elif action == "edit_user":
        userId = request.form["user-id"]
        editType = request.form["edit-user-radio"]
        data = request.form["value"]
        result = manager_editUser(editType, data, userId)
        return jsonify({"msg": result})

    else:
        return jsonify({"msg": "非法操作！未知的操作类型"})


# 用户反馈管理
@app_user_mgr.route("/manager/issue/<action>", methods=["POST"])
@login_required
@state_check_required
@check_access("admins")
def issue_collect(action):
    if action == "query_list":
        start = int(request.form["start"])
        length = int(request.form["length"])

        db = DBManager()
        issue_list = db.query_issue_table(start, length)
        db.close_connection()

        return table_response(issue_list)

    elif action == "query_list_last":
        length = int(request.form["length"])
        db = DBManager()
        issue_list = db.query_issue_table_last(length)
        db.close_connection()
        return table_response(issue_list)

    elif action == "remove_issue":
        issueId = request.form["issue-id"]
        db = DBManager()
        result = db.delete_data("issue_list", issueId)
        db.close_connection()
        return jsonify({"msg": result})

    else:
        return jsonify({"msg": "非法操作！未知的操作类型"})
