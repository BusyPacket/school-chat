# 说明文档

## 项目背景

2024年1月5日，我萌生了制作一个聊天室的想法，于是便有了这个项目。
2025年4月，本项目的新功能开发正式结束，此后仅进行维护工作。
高中毕业之际，该项目作为毕业设计向全班同学进行了演示，谨此纪念我的高中生活。

## 网站功能

- 技术选型
    - 使用前后端分离的技术框架，前端为原生编写，后端采用 Python Flask，数据库采用 SQLite3，反向代理采用 nginx
    - 前端除 socket 库外均为原生编写，js 代码兼容 es6 及以上，建议使用最新版浏览器 chrome/edge 浏览器访问
    - 采用响应式布局，手机、Pad、电脑均可正常且舒适的使用网站
- 运维系统
    - 拥有配置文件
    - 支持 nginx 代理
    - 支持 systemd
    - 配有日志系统
    - 更新日志页面，根据 markdown 格式自动生成 html 页面
- 用户系统
    - 支持注册账号，使用哈希技术加密存储的密码，设有根据 IP 地址判断的防止批量恶意注册的功能
    - 支持用户修改用户名、密码，支持问题反馈
- 管理系统
    - 管理员用户支持增删查改用户
    - 配有问题反馈模块，管理员可以查收用户的留言
    - 管理员可以动态添加/删除聊天频道
    - 管理员可以为每个频道设置单独的访问权限
- 聊天系统
    - 使用 websocket 技术实现以节省通信开销、降低延迟
    - 支持多频道聊天
    - 用户账户被封禁会被禁言
    - 支持发送普通文本、代码块、图片、文件，支持回复消息
    - 支持显示最近 30 条历史消息
    - 支持显示消息发送者 IP 地址
    - 支持客户端显示连接状态、显示在线列表
- 笔记系统
    - 支持新建删除重命名笔记本
    - 支持导出笔记为 txt 格式
    - 支持显示上一次保存时间

- 网盘系统，分为资源盘和私人盘
    - 资源盘内资源为管理员手动上传的内容，设有分类功能
    - 私人盘为每个用户的私人网盘，默认分配 1GB 的存储空间，设有配额系存储空间，实时向用户展示剩余存储空间

## 注意事项

- 如果没有采用 systemd 部署，务必先 cd 进项目根目录再运行 main.py
- 网站运行时，请通过 web 去更改设置，不要去手动改 config.toml，有可能出问题的！config.toml 只能程序关闭的时候去手动修改
- 默认管理员用户 root，密码 schoolchat，首次部署后请务必登录 root 账号修改默认密码，否则会有严重的安全隐患！
- 如何进入管理界面：登录后，进入首页上方的个人中心，如果你的账户隶属于 admins 组，那么侧边栏中会显示“网站管理”
- 如何配置聊天频道：修改 config.toml 或者在 web 管理界面修改

## 首次部署

本项目使用 [uv](https://docs.astral.sh/uv/) 进行包管理，`uv` 是一款用 Rust 编写的极速 Python 包管理器。

默认的访问地址是 `127.0.0.1:8080`，如果没有 nginx 代理并且要其他主机可以访问，需要去 `config.tmol` 里修改 ip 和端口
建议搭配 nginx 使用，nginx 的配置在下文中已经给出，记得开机自启 nginx

下面是 linux 部署脚本

```bash
#!/bin/bash
firewall-cmd --add-port={8080,7777}/tcp
firewall-cmd --add-port={8080,7777}/tcp --per
tmp_dir="/opt/web"
mkdir $tmp_dir
cd $tmp_dir
git clone https://gitee.com/busypacket/school-chat
cd school-chat

# 安装 uv（如果未安装）
pip install uv || curl -LsSf https://astral.sh/uv/install.sh | sh

uv sync
source .venv/bin/activate
python3 db_init.py
echo "数据库初始化成功，默认管理用户 root，密码 schoolchat，请务必登录root账号修改默认密码，否则会有严重的安全隐患！"

cat <<EOF > /etc/systemd/system/web.service
[Unit]
Description=school-chat Application
After=network.target

[Service]
User=root
Group=root
WorkingDirectory=/opt/web/school-chat
ExecStart=/opt/web/school-chat/.venv/bin/python /opt/web/school-chat/main.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable web.service --now

```

nginx 最好是 1.27.4及以上的版本，web-socket 有要求

nginx 代理配置（没有证书可以自签名一个）

```text
events {
    worker_connections  1024;
}

http {
    client_max_body_size 1024m;
    server {
        listen 80;
        server_name 192.168.100.200;

        location /socket.io/ {
            proxy_pass http://localhost:8080/socket.io/;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_read_timeout 86400;
        }

        location / {
            proxy_pass http://localhost:8080;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
    server {
        listen       7777 ssl;
        server_name  192.168.100.200;
        #root         /usr/share/nginx/html;
        #rewrite ^/(.*)$ https://127.0.0.1:8080/$1 permanent;
        ssl_certificate     "/etc/nginx/tls/web.crt";
        ssl_certificate_key "/etc/nginx/tls/web.key";
        location /socket.io/ {
            proxy_pass http://localhost:8080/socket.io/;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_read_timeout 86400;
        }

        location / {
            proxy_pass http://localhost:8080;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}

```
