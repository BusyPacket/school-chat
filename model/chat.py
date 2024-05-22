import json, os, toml
from pathlib import Path
from urllib.parse import quote
from flask import Blueprint, request, jsonify, send_file
from flask_login import login_required, current_user
from flask_socketio import Namespace, emit, send, disconnect

from model.log import logger
from model.utils import make_file_name, get_timestamp, check_ip_range
from model.decorator import state_check_required


app_chat = Blueprint("app_chat", __name__)


def init_chat_channels(socketio):
    config = toml.load('config.toml')
    for channel in config['chat']['channels']:
        socketio.on_namespace(MySocketio('/chat/channel/' + channel['namespace'], channel['channel_name'], channel['access_group']))


@app_chat.route('/chat/get_channels', methods=['GET'])
@login_required
@state_check_required
def get_channels():
    config = toml.load('config.toml')
    json_dict = {
        'channels': config['chat']['channels']
    }
    return jsonify(json_dict)


@app_chat.route('/chat/upload_media', methods=['POST'])
@login_required
@state_check_required
def upload_media():
    if 'img' in request.files:
        file = request.files['img']
        file_type = 'img'
    elif 'file' in request.files:
        file = request.files['file']
        file_type = 'file'
    else:
        return 'No file part', 400

    if file:
        # 获取并处理文件名
        o_filename = file.filename
        fileExtension = Path(o_filename)
        filename = make_file_name(fileExtension)

        # 目录处理
        current_dir = os.getcwd()  # 获取当前 Python 程序文件的目录
        
        if file_type == 'img':
            upload_folder = os.path.join(current_dir, 'static', 'chat_tmp', 'img')  # 设置相对路径
        elif file_type == 'file':
            upload_folder = os.path.join(current_dir, 'static', 'chat_tmp', 'file')
        else:
            return 'unknown type', 400

        os.makedirs(upload_folder, exist_ok=True)  # 确保上传路径存在，如果不存在则创建
        # 保存文件
        file.save(os.path.join(upload_folder, filename))
        return jsonify(filename)

    return 'Something went wrong', 400

root_path = os.path.join(os.getcwd(), "./static/chat_tmp/file")

@app_chat.route("/chat/download_media/<filename>", methods=['GET'])
@login_required
@state_check_required
def download_media(filename):
    encoded_filename = quote(filename)
    filename_list = encoded_filename.split(".")[-2:]
    o_filename = filename_list[-2] + "." + filename_list[-1]
    
    file_path = os.path.join(root_path, filename)
    return send_file(
            file_path,
            as_attachment=True,
            download_name=o_filename
        )
    return abort(404)

# my_socket_io
class Message:
    def __init__(self, sender: str, send_time: str, data_type: int, data: str):
        self.sender: str = sender
        self.sender_ip: str = request.headers.get('X-Forwarded-For') if request.headers.get('X-Forwarded-For') else request.remote_addr
        self.send_time: str = send_time
        self.data_type: int = data_type
        self.data: str = data

class MediaMessage(Message):
    def __init__(self, sender: str, send_time: str, data_type: int, f_filename: str, o_filename: str):
        super().__init__(sender, send_time, data_type, "")
        # 初始化子类特有的属性
        self.f_filename: str = f_filename
        self.o_filename: str = o_filename


class HistoryMsg:
    def __init__(self):
        self.history_messages = []
        self.chat_online_list = []

    def history_msg_add(self, message):
        max_history_msg_num = 50 # 只保留最近的 50 条消息
        self.history_messages.append(message)
        if len(self.history_messages) > max_history_msg_num:
            self.history_messages = self.history_messages[-max_history_msg_num:]


def text_msg(sender: str, send_time: str, data: str) -> str:
    return json.dumps(Message(sender, send_time, 'text', data).__dict__)


def code_msg(sender: str, send_time: str, data: str) -> str:
    return json.dumps(Message(sender, send_time, 'code', data).__dict__)


def img_msg(sender: str, send_time: str, f_filename: str) -> str:
    return json.dumps(MediaMessage(sender, send_time, 'img', f_filename, "").__dict__)

def file_msg(sender: str, send_time: str, f_filename: str, o_file_name: str) -> str:
    return json.dumps(MediaMessage(sender, send_time, 'file', f_filename, o_file_name).__dict__)


class MySocketio(Namespace):
    def __init__(self, namespace, channel, access_group):
        super().__init__(namespace)
        self.channel = channel
        self.history_msg = HistoryMsg()
        self.access_group = access_group

    def system_notifications(self, msg):
        emit('system_notifications', msg, broadcast=True)

    def access_check(self, user):
        if not user.state:
            self.system_notifications(f"用户 {user.username} 已被封禁，警钟长鸣")
            emit('error', 'account_ban')
            return False

        elif self.access_group not in user.groups:
            emit('error', 'no_permission')
            return False

        elif not self.check_ip_range_socket():
            self.system_notifications(f"用户 {user.username} 试图伪造ip，请仔细甄别！")
            emit('error', 'invalid_ip')
            return False
        
        return True

    def check_ip_range_socket(self):
        ip = request.headers.get('X-Forwarded-For') if request.headers.get('X-Forwarded-For') else request.remote_addr
        ip_range = [str(i) for i in range(1, 10)]
        ip_split = ip.split(".")
        if ip_split[0] == "130" and ip_split[1] == "130" and ip_split[2] in ip_range:
            num = int(ip_split[3])
            if num < 101 or num > 140:
                return False
        return True

    def on_connect(self):
        if self.access_check(current_user):
            username = current_user.username
            if username not in self.history_msg.chat_online_list:
                self.history_msg.chat_online_list.append(username)
                emit('update_chat_online_list', self.history_msg.chat_online_list, broadcast=True)
                emit('history_messages', self.history_msg.history_messages, to=request.sid) # to=request.sid 发给发起者
                emit('join')
                self.system_notifications(f"{username} 加入了 {self.channel}频道")       
                logger.info(f'聊天系统：{username} 加入了 {self.channel}频道')

    def on_disconnect(self):
        if self.access_check(current_user):
            username = current_user.username
            if username in self.history_msg.chat_online_list:
                self.history_msg.chat_online_list.remove(username)
                emit('update_chat_online_list', self.history_msg.chat_online_list, broadcast=True)
                self.system_notifications(f"{username} 离开了 {self.channel}频道")
                logger.info(f'聊天系统：{username} 离开了 {self.channel}频道')

    def on_message(self, message):
        if not self.access_check(current_user):
            disconnect()
            return
        
        msg = json.loads(message)
        if len(msg["message"]) < 2005:
            username = current_user.username
            timestamp = get_timestamp()
            
            if msg['send_type'] == 'text':
                data = text_msg(username, timestamp, msg["message"])
                
            elif msg['send_type'] == 'code':
                data = code_msg(username, timestamp, msg["message"])
                
            else:
                logger.warning(f'聊天系统：收到一条未知类型的消息')
            
            logger.info(f'IP地址为{json.loads(data)["sender_ip"]}的用户"{username}"发送{msg["send_type"]}类型消息：{msg["message"].strip()}')
            self.history_msg.history_msg_add(data)
            emit('message', data, broadcast=True)

    def on_media(self, msg):
        msg = json.loads(msg)
        username = current_user.username
        timestamp = get_timestamp()

        if msg['send_type'] == 'img':
            data = img_msg(username, timestamp, msg["f_filename"])
                
        elif msg['send_type'] == 'file':
            data = file_msg(username, timestamp, msg["f_filename"], msg["o_filename"])
            
        else:
            logger.warning(f'聊天系统：收到一条未知类型的消息')

        logger.info(f'IP地址为{json.loads(data)["sender_ip"]}的用户"{username}"在聊天室上传了资源：{msg["f_filename"].strip()}')
        self.history_msg.history_msg_add(data)
        emit('message', data, broadcast=True)
