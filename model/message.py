import json


class Message:
    def __init__(self, sender: str, send_time: str, data_type: int, data: str, o_file_name: str):
        self.sender: str = sender
        self.send_time: str = send_time
        self.data_type: int = data_type
        self.data: str = data
        self.o_file_name: str = o_file_name


def text_msg(sender: str, send_time: str, data: str) -> str:
    return json.dumps(Message(sender, send_time, 'text', data, "").__dict__)


def code_msg(sender: str, send_time: str, data: str) -> str:
    return json.dumps(Message(sender, send_time, 'code', data, "").__dict__)


def img_msg(sender: str, send_time: str, data: str) -> str:
    return json.dumps(Message(sender, send_time, 'imgName', data, "").__dict__)

def file_msg(sender: str, send_time: str, data: str, o_file_name: str) -> str:
    return json.dumps(Message(sender, send_time, 'fileName', data, o_file_name).__dict__)