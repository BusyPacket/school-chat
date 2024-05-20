import tomlkit

class ConfigMgr():
    def read_channel_show(self, start, length):
        with open('config.toml', 'r', encoding='utf-8') as f:
            config = tomlkit.parse(f.read())
        channels = config['chat']['channels'][start:start+length]
        return channels

    def read_channel(self):
        with open('config.toml', 'r', encoding='utf-8') as f:
            config = tomlkit.parse(f.read())
        return config

    def write_channel(self, config):
        with open('config.toml', 'w', encoding='utf-8') as f:
            f.write(tomlkit.dumps(config))

    def check_duplicate_channel(self, config, channel_name):
        channels = [channel['namespace'] for channel in config['chat']['channels']]
        if channel_name in channels:
            return True
        return False

    def add_channel(self, namespace, channel_name, access_group):
        config = self.read_channel()
        
        if self.check_duplicate_channel(config, namespace):
            return "命名空间重名"
        
        new_channel = {
            'namespace': namespace,
            'channel_name': channel_name,
            'access_group': access_group
        }
        config['chat']['channels'].append(new_channel)
        self.write_channel(config)
        
        return "添加频道成功"

    def del_channel(self, namespace):
        config = self.read_channel()
        new_channels = [channel for channel in config['chat']['channels'] if channel['namespace'] != namespace]
        
        if len(new_channels) == len(config['chat']['channels']):
            return f"配置文件中不存在命名空间{namespace}，但是运行中的命名空间{namespace}已被正确删除"
        
        config['chat']['channels'] = new_channels
        self.write_channel(config)
        
        return "已动态删除该频道并从配置文件中移除"

config_mgr = ConfigMgr()
