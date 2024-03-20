# 使用指南

1. git clone 后先执行一下 db_init.py，这会初始化数据库并创建用户 root（密码 schoolchat，属于 admins 组）
2. 确保你的环境中已经安装了 requirement.txt 中的依赖
3. 运行 app.py
4. 浏览器访问 127.0.0.1:8080 （要改 ip 和端口去 config.toml 里改），其他主机如果访问不了网站，建议检查服务器的防火墙设置

# 说明

如何进入管理界面：
登录后，进入首页上方的个人中心，如果你的账户隶属于 admins 组，那么侧边栏中会显示“网站管理”

如何配置聊天频道：
修改 config.toml 或者在 web 管理界面修改

注意事项：
程序运行的时候，通过 web 去更改设置，不要去手动改 config.toml，有可能出问题的，config.toml 只能程序关闭的时候去手动修改
