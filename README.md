# 使用指南

1. git clone 后务必先 cd 进项目根目录
2. 执行 python -m venv venv 后执行 pip install -r requirement.txt，python3.9 和 python3.12 实测可用
3. 执行 db_init.py，这会初始化数据库并创建用户 root（密码 schoolchat，属于 admins 组）
4. 更改 config.toml 里的 ip 地址和端口（如果要本机跑 nginx 代理那可以不改 ip）
5. 运行 app.py
6. 浏览器访问 127.0.0.1:8080，其他主机如果访问不了网站，建议检查服务器的防火墙设置

## 说明

如何进入管理界面：
登录后，进入首页上方的个人中心，如果你的账户隶属于 admins 组，那么侧边栏中会显示“网站管理”

如何配置聊天频道：
修改 config.toml 或者在 web 管理界面修改

注意事项：
程序运行的时候，通过 web 去更改设置，不要去手动改 config.toml，有可能出问题的，config.toml 只能程序关闭的时候去手动修改

## nginx 代理配置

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
