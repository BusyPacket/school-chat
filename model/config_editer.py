import tomlkit
import os
def read_channel_show():
    with open('config.toml', 'r', encoding='utf-8') as f:
        config = tomlkit.parse(f.read())
    return config['chat']['channels']

def read_channel():
    with open('config.toml', 'r', encoding='utf-8') as f:
        config = tomlkit.parse(f.read())
    return config


def write_channel(config):
    with open('config.toml', 'w', encoding='utf-8') as f:
        f.write(tomlkit.dumps(config))


def check_duplicate_channel(config, channel_name):
    channels = [channel['channel'] for channel in config['chat']['channels']]
    if channel_name in channels:
        return True
    return False


def add_channel(channel, channel_name, access_group):
    config = read_channel()
    
    if check_duplicate_channel(config, channel):
        return "命名空间重名"
    
    new_channel = {
        'channel': channel,
        'channel_name': channel_name,
        'access_group': access_group
    }
    config['chat']['channels'].append(new_channel)
    write_channel(config)
    
    return "添加频道成功"


def del_channel(channel_channel):
    config = read_channel()
    new_channels = [channel for channel in config['chat']['channels'] if channel['channel'] != channel_channel]
    
    if len(new_channels) == len(config['chat']['channels']):
        return f"{channel_channel} not found"
    
    config['chat']['channels'] = new_channels
    write_channel(config)
    
    return "从配置文件删除成功，彻底删除需要重启web"

#print(add_channel("public", "2", "3"))
#print(del_channel("1"))
#print(read_channel_show())
