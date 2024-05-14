// 全局常量
const msgWindowElement = document.getElementById("msg_window");
const input = document.getElementById("msg_in");
const inputCharNumElement = document.getElementById("input_num");
const maxInputCharNum = 2000;
const defaultInputChar = "字数: 0/" + maxInputCharNum;

// 全局变量
let my_socket = null;

// 初始化
document.addEventListener("DOMContentLoaded", (event) => {
    const show_channel_name = document.getElementById("channel");
    // 房间获取
    fetch("/api/get_channels")
        .then((response) => response.json())
        .then((data) => {
            const channels_list = document.getElementById("channel_list");
            for (const channel of data.channels) {
                const list_node = document.createElement("li");
                list_node.textContent = channel.channel_name + "频道";
                list_node.onclick = () => {
                    show_channel_name.textContent = channel.channel_name;
                    join_channel(channel.namespace);
                    document.getElementById("msg_in").value = "";
                };
                channels_list.appendChild(list_node);
            }
        })
        .catch((error) => {
            console.log(error);
        });
    join_channel("public");
    show_channel_name.textContent = "公共";

    // 回到底部按钮
    window.toButtom = function () {
        msgWindowElement.scrollTop = msgWindowElement.scrollHeight;
    };

    // enter 绑定
    input.addEventListener("keyup", function (event) {
        event.preventDefault();
        if (event.keyCode === 13) {
            document.getElementById("send_button").click();
        }
    });

    // 绑定按钮点击事件到对应的input元素
    function bindButtonToInputById(buttonId, inputId) {
        document
            .getElementById(buttonId)
            .addEventListener("click", function () {
                document.getElementById(inputId).click();
            });
    }
    bindButtonToInputById("uploadImgButton", "imageInput");
    bindButtonToInputById("uploadFileButton", "fileInput");

    // 输入框字数计数
    inputCharNumElement.textContent = defaultInputChar;
    input.addEventListener("input", function () {
        inputCharNumElement.style.color =
            this.value.length > maxInputCharNum ? "red" : "grey";
        inputCharNumElement.textContent =
            "字数: " + this.value.length + "/" + maxInputCharNum;
    });
    document
        .getElementById("send_text_mode_button")
        .addEventListener("click", function () {
            inputTextMsgMode.toggleSendTextMode();
        });
});
// 文字输入模式
const inputTextMsgMode = {
    mode: false,
    toggleSendTextMode: function () {
        this.mode = !this.mode;
        document.getElementById("send_text_mode_button").style.backgroundColor =
            this.mode ? "rgba(0, 0, 0, 0.1)" : "rgba(0, 0, 0, 0)";
    },
};

function join_channel(channel) {
    if (my_socket != null) {
        if (my_socket.socket.connected) {
            my_socket.socket.disconnect();
        }
        my_socket = null;
    }
    msgWindowElement.innerHTML = "";
    my_socket = new SocketIo(channel);
}

// 文字发送处理
window.send = function () {
    // 消息不为空才会发送到后端
    if (!my_socket.socket.connected || !msg_in.value.trim()) return;
    if (msg_in.value.length > maxInputCharNum) {
        alert("字数超出限制");
        return;
    }
    const data = {
        send_type: inputTextMsgMode.mode ? "code" : "text",
        message: msg_in.value,
    };
    my_socket.send(JSON.stringify(data));
    msg_in.value = ""; // 发送完就清空聊天窗口
    inputCharNumElement.textContent = `字数: 0/${maxInputCharNum}`;
};

// 图片发送处理
document.getElementById("imageInput").addEventListener("change", function () {
    const file = this.files[0]; // 获取选择的文件对象
    if (file) {
        const formData = new FormData();
        formData.append("static_img", file); // 添加文件对象
        fetch("/upload_static", {
            method: "POST",
            body: formData,
        })
            .then((response) => response.json())
            .then(function (fileName) {
                const data = {
                    send_type: "img",
                    message: fileName,
                };
                my_socket.send(JSON.stringify(data));
            })
            .catch(function (error) {
                console.error("图片上传失败：", error);
            });
    }
    // 清空input元素的值
    this.value = "";
});

// 文件发送处理
document.getElementById("fileInput").addEventListener("change", function () {
    const file = this.files[0]; // 获取选择的文件对象
    if (file) {
        const formData = new FormData();
        formData.append("static_file", file);
        fetch("/upload_static", {
            method: "POST",
            body: formData,
        })
            .then((response) => response.json())
            .then(function (fileName) {
                const data = {
                    send_type: "file",
                    message: fileName,
                    o_file_name: file.name,
                };
                my_socket.send(JSON.stringify(data));
            })
            .catch(function (error) {
                console.error("文件上传失败：", error);
            });
    }
    // 清空input元素的值
    this.value = "";
});

class SocketIo {
    constructor(channel) {
        this.channel = channel;
        this.url = "/chat/" + channel;
        this.socket = io.connect(this.url);
        this.statusElement = document.getElementById("websocket_status");
        this.onlineListElement = document.getElementById("chat_online_list");
        this.socket.on("connect", () => {});
        this.socket.on("disconnect", () => {
            this.statusElement.innerHTML = "断开连接";
            this.statusElement.style.color = "red";
        });

        // 用户消息接收显示
        this.addUserMsgEntity = (message) => {
            message = JSON.parse(message);
            let msgElement = undefined;
            switch (message.data_type) {
                case "text":
                    msgElement = new TextMsg(message);
                    break;
                case "code":
                    msgElement = new CodeMsg(message);
                    break;
                case "imgName":
                    msgElement = new ImgMsg(message);
                    break;
                case "fileName":
                    msgElement = new FileMsg(message);
                    break;
                default:
                    msgElement = new TextMsg(message);
            }
            msgWindowElement.appendChild(msgElement.container);
        };

        // 系统消息接收显示
        this.addSystemMsgEntity = (message) => {
            const sender = document.createElement("p");
            sender.classList.add("msg_system");
            sender.textContent = "系统：" + message;

            const container = document.createElement("div");
            container.classList.add("msg");
            container.appendChild(sender);

            msgWindowElement.appendChild(container);
        };

        this.socket.on("join", (sys_msg) => {
            const textAreaElement = document.getElementById("msg_in");
            const socketError = (msg) => {
                this.socket.io.opts.transports = ["polling"]; // 禁用重新连接
                this.socket.disconnect();
                this.onlineListElement.innerHTML = "";
                this.statusElement.style.color = "red";
                this.statusElement.innerHTML = msg;
                textAreaElement.setAttribute("readonly", "readonly");
                document.getElementById("input_num").textContent =
                    defaultInputChar;
                sys_msg = msg;
            };

            if (sys_msg === "no_permission") {
                socketError("权限不足");
            } else if (sys_msg === "account_ban") {
                socketError("账号封禁中");
            } else if (sys_msg === "invalid_ip") {
                socketError("非法ip");
            } else {
                this.socket.io.opts.transports = ["polling", "websocket"]; // 启用重新连接
                this.statusElement.innerHTML = "正常";
                this.statusElement.style.color = "green";
                textAreaElement.removeAttribute("readonly");
            }
            this.addSystemMsgEntity(sys_msg);
        });
        this.socket.on("ban", function (sys_msg) {
            this.addSystemMsgEntity(sys_msg);
        });
        this.socket.on("quit", function (sys_msg) {
            this.addSystemMsgEntity(sys_msg);
        });

        this.socket.on("update_chat_online_list", (chat_online_list) => {
            this.onlineListElement.innerHTML = "";
            for (const username of chat_online_list) {
                const li = document.createElement("li");
                li.textContent =
                    username.length > 7
                        ? username.slice(0, 6) + "..."
                        : username;
                this.onlineListElement.appendChild(li);
            }
        });

        // 历史消息处理
        this.socket.on("history_messages", (history_messages) => {
            for (let msg of history_messages) {
                this.addUserMsgEntity(msg);
            }
            this.addSystemMsgEntity("以上是历史消息");
            msgWindowElement.scrollTop = msgWindowElement.scrollHeight; // 滚动到最底部
        });

        // 消息接收处理
        this.socket.on("message", (msg) => {
            this.addUserMsgEntity(msg);
        });
    }

    send(data) {
        this.socket.emit("message", data);
    }
}

class Msg {
    constructor(msg) {
        const senderIp = document.createElement("span");
        senderIp.classList.add("msg_send_time");
        senderIp.textContent = "(" + msg.sender_ip + ")";

        const send_time = document.createElement("span");
        send_time.classList.add("msg_send_time");
        send_time.textContent = timestampToTime(msg.send_time);

        const sender = document.createElement("p");
        sender.classList.add("msg_sender");
        sender.textContent = msg.sender;
        sender.appendChild(senderIp);
        sender.appendChild(send_time);

        this.container = document.createElement("div");
        this.container.classList.add("msg");
        this.container.appendChild(sender);
    }
}

class TextMsg extends Msg {
    constructor(msg) {
        super(msg);

        const text = document.createElement("p");
        text.classList.add("text");
        text.innerHTML = msg.data.replace(/\n/g, "<br>");
        this.container.appendChild(text);
    }
}

class CodeMsg extends Msg {
    constructor(msg) {
        super(msg);

        let code = msg.data;
        code = code.replace(/ /g, "&nbsp;");
        code = code.replace(/\n/g, "<br>");

        const codeBlock = document.createElement("div");
        codeBlock.classList.add("msg_code");
        codeBlock.innerHTML = code;

        const copyButton = document.createElement("button");
        copyButton.classList.add("copy_button");
        copyButton.style.position = "absolute";
        copyButton.style.top = "47px";
        copyButton.style.right = "15px";
        copyButton.setAttribute("type", "button");
        copyButton.textContent = "复制";
        copyButton.addEventListener("click", function () {
            const copyCode = codeBlock.innerText;
            const textarea = document.createElement("textarea"); // 创建一个临时的textarea元素，并将代码块的内容设置为其值
            textarea.value = copyCode;
            document.body.appendChild(textarea);
            textarea.select(); // 选中textarea中的文本
            document.execCommand("copy"); // 执行复制操作
            document.body.removeChild(textarea); // 移除临时的textarea元素
            this.textContent = "复制成功";
            setTimeout(() => {
                this.textContent = "复制";
            }, 2000); // 2秒后恢复原始文本
        });

        this.container.appendChild(codeBlock);
        this.container.appendChild(copyButton);
        this.container.style.position = "relative";
    }
}

class ImgMsg extends Msg {
    constructor(msg) {
        super(msg);

        const img = document.createElement("img");
        img.src = "../static/chat_tmp/img/" + msg.data;

        this.container.appendChild(img);
    }
}

class FileMsg extends Msg {
    constructor(msg) {
        super(msg);

        const svg = document.createElement("img"); // 左边里面的文件图标
        svg.classList.add("file_svg");
        svg.src = "../static/svg/icon_file.svg";

        const fileName = document.createElement("p");
        fileName.textContent = msg.o_file_name;

        const file_show = document.createElement("div");
        file_show.classList.add("file_show");
        file_show.appendChild(svg);
        file_show.appendChild(fileName);

        const a_svg = document.createElement("img");
        a_svg.classList.add("a_svg");
        a_svg.src = "../static/svg/icon_download.svg";

        const a = document.createElement("a"); // 下载链接
        a.href = "../static/chat_tmp/file/" + msg.data; // 文件url
        a.download = msg.o_file_name; // 下载下来的新文件名，但是大概率会被浏览器安全策略屏蔽
        a.appendChild(a_svg);

        const fileBox = document.createElement("div");
        fileBox.classList.add("msg_file");
        fileBox.appendChild(file_show);
        fileBox.appendChild(a);

        this.container.appendChild(fileBox);
    }
}
