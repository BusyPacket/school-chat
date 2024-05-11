from .utils import *
from flask_socketio import Namespace, emit, send, disconnect
import json


class Message:
    def __init__(self, sender: str, send_time: str, data_type: int, data: str, o_file_name: str):
        self.sender: str = sender
        self.send_time: str = send_time
        self.data_type: int = data_type
        self.data: str = data
        self.o_file_name: str = o_file_name


class HistoryMsg:
    def __init__(self):
        self.history_messages = []
        self.chat_online_list = []

    def history_msg_add(self, message):
        
        self.history_messages.append(message)
        # 只保留最近的 50 条消息
        if len(self.history_messages) > 50:
            self.history_messages = self.history_messages[-50:]


def text_msg(sender: str, send_time: str, data: str) -> str:
    return json.dumps(Message(sender, send_time, 'text', data, "").__dict__)


def code_msg(sender: str, send_time: str, data: str) -> str:
    return json.dumps(Message(sender, send_time, 'code', data, "").__dict__)


def img_msg(sender: str, send_time: str, data: str) -> str:
    return json.dumps(Message(sender, send_time, 'imgName', data, "").__dict__)

def file_msg(sender: str, send_time: str, data: str, o_file_name: str) -> str:
    return json.dumps(Message(sender, send_time, 'fileName', data, o_file_name).__dict__)


class MySocketio(Namespace):
    def __init__(self, namespace, channel, access_group):
        super().__init__(namespace)
        self.channel = channel
        self.history_msg = HistoryMsg()
        self.access_group = access_group

    def on_connect(self):
        username = current_user.username
        if self.access_group not in current_user.groups:
            emit('join', 'no_permission')
        elif not current_user.state:
            emit('ban', f'系统：用户 {username} 已被封禁，警钟长鸣', broadcast=True)
            emit('join', 'account_ban')
        else:
            if username not in self.history_msg.chat_online_list:
                self.history_msg.chat_online_list.append(username)
                emit('update_chat_online_list', self.history_msg.chat_online_list, broadcast=True)
                emit('history_messages', self.history_msg.history_messages, to=request.sid) # to=request.sid 发给发起者
                emit('join', f'系统：{username} 加入了 {self.channel}频道', broadcast=True)
                logger.info(f'聊天系统：{username} 加入了 {self.channel}频道')

    def on_disconnect(self):
        username = current_user.username
        if username in self.history_msg.chat_online_list:
            self.history_msg.chat_online_list.remove(username)
            emit('update_chat_online_list', self.history_msg.chat_online_list, broadcast=True)
            emit('quit', f'系统：{username} 离开了 {self.channel}频道', broadcast=True)
            logger.info(f'聊天系统：{username} 离开了 {self.channel}频道')

    def on_message(self, message):
        username = current_user.username
        if not current_user.state:
            emit('ban', f'系统：用户 {username} 已被封禁，警钟长鸣', broadcast=True)
            emit('join', 'account_ban')
        else:
            timestamp = get_timestamp()
            msg = json.loads(message)
            if msg['send_type'] == 'text':
                data = text_msg(username, timestamp, msg['message'])
            elif msg['send_type'] == 'code':
                data = code_msg(username, timestamp, msg['message'])
            elif msg['send_type'] == 'img':
                data = img_msg(username, timestamp, msg['message'])
            elif msg['send_type'] == 'file':
                data = file_msg(username, timestamp, msg['message'], msg['o_file_name'])
            else:
                logger.info(f'聊天系统：收到一条未知类型的消息')
            logger.info(f'聊天系统：消息：' + data)
            self.history_msg.history_msg_add(data)
            emit('message', data, broadcast=True)
