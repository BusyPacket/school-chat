import json

from flask import request, session
from flask_socketio import Namespace, emit, send, disconnect
from flask_login import current_user
from threading import Timer

from model.history_msg import HistoryMsg
from model.utils import get_timestamp
from model.message import code_msg, text_msg, img_msg, file_msg


class MySocketio(Namespace):
    def __init__(self, namespace, channel, access_group):
        super().__init__(namespace)
        self.channel = channel
        self.history_msg = HistoryMsg()
        self.access_group = access_group

    def on_connect(self):
        if self.access_group not in current_user.groups:
            emit('join', 'no_permission')
        else:
            username = current_user.username
            if username not in self.history_msg.chat_online_list:
                self.history_msg.chat_online_list.append(username)
                emit('update_chat_online_list', self.history_msg.chat_online_list, broadcast=True)
                emit('history_messages', self.history_msg.history_messages, to=request.sid) # to=request.sid 发给发起者
                emit('join', f'系统：{username} 加入了 {self.channel}频道', broadcast=True)
                print('join', f'系统：{username} 加入了 {self.channel}频道')
            print('join', self.channel, self.history_msg.chat_online_list)

    def on_disconnect(self):
        username = current_user.username
        if username in self.history_msg.chat_online_list:
            self.history_msg.chat_online_list.remove(username)
            emit('update_chat_online_list', self.history_msg.chat_online_list, broadcast=True)
            emit('quit', f'系统：{username} 离开了 {self.channel}频道', broadcast=True)
            print('quit', f'系统：{username} 离开了 {self.channel}频道')
        print('quit', self.channel, self.history_msg.chat_online_list)

    def on_message(self, message):
        username = current_user.username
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
            print("收到一条未知类型的消息")
        print("chat_room_msg " + data)
        self.history_msg.history_msg_add(data)
        emit('message', data, broadcast=True)
