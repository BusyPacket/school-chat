# 说明文档

## 注意事项

务必先 cd 进项目根目录再运行 py 程序
程序运行的时候，通过 web 去更改设置，不要去手动改 config.toml，有可能出问题的，config.toml 只能程序关闭的时候去手动修改

如何进入管理界面：
登录后，进入首页上方的个人中心，如果你的账户隶属于 admins 组，那么侧边栏中会显示“网站管理”

如何配置聊天频道：
修改 config.toml 或者在 web 管理界面修改

## 首次部署

默认的访问地址是 127.0.0.1:8080，如果没有 nginx 代理并且要其他主机可以访问，需要去 config.tmol 里修改 ip 和端口
建议搭配 nginx 使用，nginx 的配置在下文中已经给出，记得开机自启 nginx

下面是 linux 部署脚本，git clone 的时候要手动输入一下账号和密码（因为这个项目目前还没公开）

```bash
#!/bin/bash
firewall-cmd --add-port={8080,7777}/tcp
firewall-cmd --add-port={8080,7777}/tcp --per
tmp_dir="/opt/web"
mkdir $tmp_dir
cd $tmp_dir
git clone https://gitee.com/busypacket/school-chat
cd school-chat
python3 -m venv venv
pip config set global.index-url https://mirrors.aliyun.com/pypi/simple
pip config set install.trusted-host mirrors.aliyun.com
pip install -r requirement.txt
python3 db_init.py
echo "数据库初始化成功，默认管理用户 root，密码 schoolchat"

cat <<EOF > /etc/systemd/system/web.service
[Unit]
Description=school-chat Application
After=network.target

[Service]
User=root
Group=root
WorkingDirectory=/opt/web/school-chat
ExecStart=/opt/web/school-chat/venv/bin/python /opt/web/school-chat/main.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable web.service --now

```

nginx 代理配置（没有证书可以自签名一个）

```text
events {
    worker_connections  1024;
}

http {
    client_max_body_size 1024m;
    server {
        server_name 192.168.100.200;
        listen 80;
        listen [::]:80;

        location / {
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header Host $host;
            proxy_pass http://localhost:8080;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
        }
    }
    server {
        listen       7777 ssl;
        server_name  192.168.100.200;
        #root         /usr/share/nginx/html;
        #rewrite ^/(.*)$ https://127.0.0.1:8080/$1 permanent;
        ssl_certificate     "/etc/nginx/tls/web.crt";
        ssl_certificate_key "/etc/nginx/tls/web.key";
        location / {
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header Host $host;
            proxy_pass http://localhost:8080;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
        }
    }
}

```
