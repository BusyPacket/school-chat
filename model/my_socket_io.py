from .utils import *
from flask_socketio import Namespace, emit, send, disconnect
import json


class Message:
    def __init__(self, sender: str, send_time: str, data_type: int, data: str, o_file_name: str):
        self.sender: str = sender
        self.sender_ip: str = request.headers.get('X-Forwarded-For') if request.headers.get('X-Forwarded-For') else request.remote_addr
        self.send_time: str = send_time
        self.data_type: int = data_type
        self.data: str = data
        self.o_file_name: str = o_file_name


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

    def access_check(self, user):
        if not user.state:
            emit('ban', f'系统：用户 {user.username} 已被封禁，警钟长鸣', broadcast=True)
            emit('join', 'account_ban')
            return False

        elif self.access_group not in user.groups:
            emit('join', 'no_permission')
            return False

        elif not self.check_ip_range_socket():
            emit('ban', f'系统：用户 {user.username} 试图伪造ip，请仔细甄别！', broadcast=True)
            emit('join', 'account_ban')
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
        if self.access_check(current_user):
            msg = json.loads(message)
            if len(msg["message"]) < 2005:
                username = current_user.username
                timestamp = get_timestamp()
                
                if msg['send_type'] == 'text':
                    data = text_msg(username, timestamp, msg["message"])
                    
                elif msg['send_type'] == 'code':
                    data = code_msg(username, timestamp, msg["message"])
                    
                elif msg['send_type'] == 'img':
                    data = img_msg(username, timestamp, msg["message"])
                    
                elif msg['send_type'] == 'file':
                    data = file_msg(username, timestamp, msg["message"], msg["o_file_name"])
                    
                else:
                    logger.warning(f'聊天系统：收到一条未知类型的消息')
                
                logger.info(f'IP地址为{json.loads(data)["sender_ip"]}的用户"{username}"发送{msg["send_type"]}类型消息：{msg["message"].strip()}')
                self.history_msg.history_msg_add(data)
                emit('message', data, broadcast=True)
