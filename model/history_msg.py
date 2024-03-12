class HistoryMsg:
    def __init__(self):
        self.history_messages = []
        self.chat_online_list = []

    def history_msg_add(self, message):
        
        self.history_messages.append(message)
        # 只保留最近的30条消息
        if len(self.history_messages) > 30:
            self.history_messages = self.history_messages[-30:]
