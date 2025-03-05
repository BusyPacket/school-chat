import json
import os
import toml
import uuid

from pathlib import Path
from urllib.parse import quote
from flask import Blueprint, request, jsonify, send_file
from flask_login import login_required, current_user
from flask_socketio import Namespace, emit, disconnect

from model.log import logger
from model.utils import make_file_name, get_timestamp
from model.decorator import state_check_required


app_chat = Blueprint("app_chat", __name__)


def init_chat_channels(socketio):
    config = toml.load("config.toml")
    for channel in config["chat"]["channels"]:
        socketio.on_namespace(
            MySocketio(
                "/chat/channel/" + channel["namespace"],
                channel["channel_name"],
                channel["access_group"],
            )
        )


@app_chat.route("/chat/get_channels", methods=["GET"])
@login_required
@state_check_required
def get_channels():
    config = toml.load("config.toml")
    json_dict = {"channels": config["chat"]["channels"]}
    return jsonify(json_dict)


@app_chat.route("/chat/upload_media", methods=["POST"])
@login_required
@state_check_required
def upload_media():
    if "img" in request.files:
        file = request.files["img"]
        file_type = "img"
    elif "file" in request.files:
        file = request.files["file"]
        file_type = "file"
    else:
        return "No file part", 400

    if file:
        # 获取并处理文件名
        o_filename = file.filename
        fileExtension = Path(o_filename)
        filename = make_file_name(fileExtension)

        # 目录处理
        current_dir = os.getcwd()  # 获取当前 Python 程序文件的目录

        if file_type == "img":
            upload_folder = os.path.join(
                current_dir, "static", "chat_tmp", "img"
            )  # 设置相对路径
        elif file_type == "file":
            upload_folder = os.path.join(current_dir, "static", "chat_tmp", "file")
        else:
            return "unknown type", 400

        os.makedirs(upload_folder, exist_ok=True)  # 确保上传路径存在，如果不存在则创建
        # 保存文件
        file.save(os.path.join(upload_folder, filename))
        return jsonify(filename)

    return "Something went wrong", 400


root_path = os.path.join(os.getcwd(), "./static/chat_tmp/file")


@app_chat.route("/chat/download_media/<filename>", methods=["GET"])
@login_required
@state_check_required
def download_media(filename):
    encoded_filename = quote(filename)
    filename_list = encoded_filename.split(".")[-2:]
    o_filename = filename_list[-2] + "." + filename_list[-1]
    file_path = os.path.join(root_path, filename)
    return send_file(file_path, as_attachment=True, download_name=o_filename)


class Message:
    def __init__(self, msg_type: str, data: str):
        self.uuid: str = str(uuid.uuid4())
        self.sender: str = current_user.username
        self.sender_ip: str = (
            request.headers.get("X-Forwarded-For")
            if request.headers.get("X-Forwarded-For")
            else request.remote_addr
        )
        self.send_time: str = get_timestamp()
        self.msg_type: str = msg_type
        self.data: str = data


class QuoteMessage(Message):
    def __init__(self, msg_type: str, data: str, quote_msg_id: str):
        super().__init__(msg_type, data)
        # 初始化子类特有的属性
        self.quote_msg_id: str = quote_msg_id


class MediaMessage(Message):
    def __init__(self, msg_type: str, f_filename: str, o_filename: str):
        super().__init__(msg_type, "")
        # 初始化子类特有的属性
        self.f_filename: str = f_filename
        self.o_filename: str = o_filename


class HistoryMsg:
    def __init__(self):
        self.history_messages = []
        self.chat_online_list = []

    def history_msg_add(self, message):
        max_history_msg_num = 50  # 只保留最近的 50 条消息
        self.history_messages.append(message)
        if len(self.history_messages) > max_history_msg_num:
            self.history_messages = self.history_messages[-max_history_msg_num:]


class MySocketio(Namespace):
    def __init__(self, namespace, channel, access_group):
        super().__init__(namespace)
        self.channel = channel
        self.history_msg = HistoryMsg()
        self.access_group = access_group

    def system_notifications(self, msg):
        emit("system_notifications", msg, broadcast=True)

    def access_check(self, user):
        if not user.state:
            self.system_notifications(f"用户 {user.username} 已被封禁，警钟长鸣")
            emit("error", "account_ban")
            return False

        elif self.access_group not in user.groups:
            emit("error", "no_permission")
            return False

        elif not self.check_ip_range_socket():
            self.system_notifications(f"用户 {user.username} 试图伪造ip，请仔细甄别！")
            emit("error", "invalid_ip")
            return False

        return True

    def check_ip_range_socket(self):
        ip = (
            request.headers.get("X-Forwarded-For")
            if request.headers.get("X-Forwarded-For")
            else request.remote_addr
        )
        if ip is None:
            return False

        ip_split = ip.split(".")
        ip_range = [str(i) for i in range(1, 10)]
        if ip_split[0] == "130" and ip_split[1] == "130" and ip_split[2] in ip_range:
            num = int(ip_split[3])
            if num < 101 or num > 140:
                return False
        return True

    def on_connect(self, namespace=None):
        if self.access_check(current_user):
            username = current_user.username
            if username not in self.history_msg.chat_online_list:
                self.history_msg.chat_online_list.append(username)
                emit(
                    "update_chat_online_list",
                    self.history_msg.chat_online_list,
                    broadcast=True,
                )
                emit(
                    "history_messages",
                    self.history_msg.history_messages,
                    to=request.sid,
                )
                emit("join")
                self.system_notifications(f"{username} 加入了 {self.channel}频道")
                logger.info(f"聊天系统：{username} 加入了 {self.channel}频道")

    def on_disconnect(self, namespace=None):
        if self.access_check(current_user):
            username = current_user.username
            if username in self.history_msg.chat_online_list:
                self.history_msg.chat_online_list.remove(username)
                emit(
                    "update_chat_online_list",
                    self.history_msg.chat_online_list,
                    broadcast=True,
                )
                self.system_notifications(f"{username} 离开了 {self.channel}频道")
                logger.info(f"聊天系统：{username} 离开了 {self.channel}频道")

    def _text_msg(self, msg_type: str, msg: str, quote_msg_id: str) -> dict:
        return QuoteMessage(msg_type, msg, quote_msg_id).__dict__

    def _media_msg(self, msg_type: str, f_filename: str, o_filename: str) -> dict:
        return MediaMessage(msg_type, f_filename, o_filename).__dict__

    def on_message(self, message):
        if not self.access_check(current_user):
            disconnect()
            return

        msg = json.loads(message)
        if len(msg["message"]) < 2005:
            msg_type: str = msg["send_type"]
            if msg_type == "text" or "code":
                data = self._text_msg(msg_type, msg["message"], msg["quote_msg_id"])
                json_data = json.dumps(data)
                logger.info(
                    f'IP地址为{data["sender_ip"]}的用户"{data["sender"]}"发送{data["msg_type"]}类型消息：{data["data"].strip()}'
                )
                self.history_msg.history_msg_add(json_data)
                emit("message", json_data, broadcast=True)

            else:
                logger.warning("聊天系统：收到一条未知类型的消息")

    def on_media(self, msg):
        if not self.access_check(current_user):
            disconnect()
            return

        msg = json.loads(msg)
        msg_type: str = msg["send_type"]
        if msg_type == "img" or "file":
            data = self._media_msg(msg_type, msg["f_filename"], msg["o_filename"])
            json_data = json.dumps(data)
            logger.info(
                f'IP地址为{data["sender_ip"]}的用户"{data["sender"]}"在聊天室上传了资源：{data["f_filename"]}'
            )
            self.history_msg.history_msg_add(json_data)
            emit("message", json_data, broadcast=True)
        else:
            logger.warning("聊天系统：收到一条未知类型的消息")
