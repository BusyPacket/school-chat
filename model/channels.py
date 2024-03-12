channels = [
    {"channel": 'public', "channel_name": '公共', "access_group": "everyone"},
    {"channel": 'competition', "channel_name": '竞赛', "access_group": "competition"},
    {"channel": '22network3', "channel_name": '22网3', "access_group": "everyone"},
]
# 计划改成yaml，在此设置频道和频道和权限，然后换个目录
# channel       后端WebSocket名字空间，建议英文
# channel_name  展示给用户的名字
# access_group  哪些组的人可以访问这个频道