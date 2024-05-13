class SocketIo {
    constructor(channel) {
        this.channel = channel;
        this.url = "/chat/" + channel;
        this.socket = io.connect(this.url);
        this.statusElement = document.getElementById("websocket_status");

        this.socket.on("connect", () => {
            this.statusElement.innerHTML = "正常";
            this.statusElement.style.color = "green";
        });
        this.socket.on("disconnect", () => {
            this.statusElement.innerHTML = "断开连接";
            this.statusElement.style.color = "red";
        });

        this.socket.on("join", (sys_msg) => {
            if (sys_msg === "no_permission") {
                this.socket.disconnect();
                sys_msg = "系统：你没有加入此频道的权限！";
                add_system_msg_entity(sys_msg);
                this.socket.io.opts.transports = ["polling"]; // 禁用重新连接
                const chat_online_list_container =
                    document.getElementById("chat_online_list");
                chat_online_list_container.innerHTML = "";
                setTimeout(() => {
                    this.statusElement.innerHTML = "权限不足";
                    this.statusElement.style.color = "red";
                }, 500); // 1秒后再次设置状态
            } else if (sys_msg === "account_ban") {
                this.socket.disconnect();
                sys_msg = "系统：该账号已被封禁！";
                add_system_msg_entity(sys_msg);
                this.socket.io.opts.transports = ["polling"]; // 禁用重新连接
                const chat_online_list_container =
                    document.getElementById("chat_online_list");
                chat_online_list_container.innerHTML = "";
                setTimeout(() => {
                    this.statusElement.innerHTML = "账号封禁中";
                    this.statusElement.style.color = "red";
                }, 500); // 1秒后再次设置状态
            } else {
                this.socket.io.opts.transports = ["polling", "websocket"]; // 启用重新连接
                add_system_msg_entity(sys_msg);
            }
        });
        this.socket.on("ban", function (sys_msg) {
            add_system_msg_entity(sys_msg);
        });
        this.socket.on("quit", function (sys_msg) {
            add_system_msg_entity(sys_msg);
        });

        this.socket.on("update_chat_online_list", function (chat_online_list) {
            const chat_online_list_container =
                document.getElementById("chat_online_list");
            chat_online_list_container.innerHTML = ""; // 清空在线用户列表
            chat_online_list.forEach(function (username) {
                const li = document.createElement("li");
                li.textContent =
                    username.length > 7
                        ? username.slice(0, 7) + "..."
                        : username;

                chat_online_list_container.appendChild(li);
            });
        });

        // 历史消息处理
        this.socket.on("history_messages", function (history_messages) {
            history_messages.forEach(function (message) {
                add_msg_entity(message);
            });
            add_system_msg_entity("系统：以上是历史消息");

            // 滚动到最底部
            function toEnd() {
                let scrollableElement = document.getElementById("msg_window");
                scrollableElement.scrollTop = scrollableElement.scrollHeight;
            }

            toEnd();
        });

        // 消息接收处理
        this.socket.on("message", function (message) {
            add_msg_entity(message);
        });
    }

    send(data) {
        this.socket.emit("message", data);
    }
}

let msg_window = document.getElementById("msg_window");

// 用户消息接收展示
function add_msg_entity(message) {
    // 把json数据变成对象
    let msg = JSON.parse(message);
    // 创建消息盒子
    let container = document.createElement("div");
    container.classList.add("msg");

    let sender = document.createElement("p");
    sender.classList.add("msg_sender");

    let senderIp = document.createElement("span");
    senderIp.classList.add("msg_send_time");

    let send_time = document.createElement("span");
    send_time.classList.add("msg_send_time");

    // 填充发送者、发送者ip、发送时间
    sender.textContent = msg.sender;
    senderIp.textContent = "(" + msg.sender_ip + ")";
    send_time.textContent = timestampToTime(msg.send_time);

    // 部署
    sender.appendChild(senderIp);
    sender.appendChild(send_time);

    container.appendChild(sender);

    if (msg.data_type === "text") {
        let p = document.createElement("p");
        p.classList.add("text");
        p.innerHTML = msg.data.replace(/\n/g, "<br>");
        container.appendChild(p);
    } else if (msg.data_type === "code") {
        let codeBlock = document.createElement("div");
        codeBlock.classList.add("msg_code");

        let code = msg.data;
        code = code.replace(/ /g, "&nbsp;");
        code = code.replace(/\n/g, "<br>");
        codeBlock.innerHTML = code;
        container.appendChild(codeBlock);

        let copyButton = document.createElement("button");
        copyButton.classList.add("copy_button");
        copyButton.setAttribute("type", "button");
        copyButton.textContent = "复制";

        container.appendChild(copyButton);

        copyButton.style.position = "absolute";
        copyButton.style.top = "47px";
        copyButton.style.right = "15px";
        container.style.position = "relative";

        copyButton.addEventListener("click", function () {
            // 获取代码块的文本内容
            let copyCode = codeBlock.innerText;

            // 创建一个临时的textarea元素，并将代码块的内容设置为其值
            let textarea = document.createElement("textarea");
            textarea.value = copyCode;

            // 将textarea元素追加到body中
            document.body.appendChild(textarea);

            // 选中textarea中的文本
            textarea.select();

            // 执行复制操作
            document.execCommand("copy");

            // 移除临时的textarea元素
            document.body.removeChild(textarea);

            // 修改复制按钮文本为“已复制”
            this.textContent = "复制成功";
            // 一个定时器来恢复按钮文本
            setTimeout(() => {
                this.textContent = "复制";
            }, 2000); // 2秒后恢复原始文本
        });
    } else if (msg.data_type === "imgName") {
        let img = document.createElement("img");
        img.src = "../static/chat_tmp/img/" + msg.data;
        container.appendChild(img);
    } else if (msg.data_type === "fileName") {
        // 外壳
        let file_box = document.createElement("div");
        file_box.classList.add("msg_file");
        // 左边的文件图标和文件名
        let file_show = document.createElement("div");
        file_show.classList.add("file_show");
        // 左边里面的文件图标
        let svg = document.createElement("img");
        svg.classList.add("file_svg");
        svg.src = "../static/svg/icon_file.svg";
        file_show.appendChild(svg);
        // 左边里面的文件名
        let fileName = document.createElement("p");
        fileName.innerText = msg.o_file_name;
        file_show.appendChild(fileName);
        // 左边小盒子添加
        file_box.appendChild(file_show);
        // 最右边的下载
        let a = document.createElement("a");
        a.href = "../static/chat_tmp/file/" + msg.data; // 地址
        a.download = msg.o_file_name; // 下载下来的新文件名，但是大概率会被浏览器安全策略屏蔽
        let a_svg = document.createElement("img");
        a_svg.classList.add("a_svg");
        a_svg.src = "../static/svg/icon_download.svg";
        a.appendChild(a_svg);
        file_box.appendChild(a);
        // 最外层添加
        container.appendChild(file_box);
    }
    msg_window.appendChild(container);
}

// 系统消息接收展示
function add_system_msg_entity(message) {
    let container = document.createElement("div");
    let sender = document.createElement("p");
    container.classList.add("msg");
    sender.classList.add("msg_system");
    sender.innerHTML = message;
    container.appendChild(sender);
    msg_window.appendChild(container);
}
