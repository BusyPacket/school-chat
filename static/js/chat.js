// 全局常量
const msgWindowElement = document.getElementById("msg_window");
const input = document.getElementById("msg_in");
input.quoteMessageId = "";
const inputCharNumElement = document.getElementById("input_num");
const quotoMsgElement = document.getElementById("quoteMessage");
const maxInputCharNum = 2000;
const defaultInputChar = "字数: 0/" + maxInputCharNum;

// 全局变量
let my_socket = null;

function clear_input() {
    input.value = "";
    input.quoteMessageId = "";
    quotoMsgElement.style.display = "none";
    quotoMsgElement.innerHTML = "";
}
function clear_input_quto_msg() {
    input.quoteMessageId = "";
    quotoMsgElement.style.display = "none";
    quotoMsgElement.innerHTML = "";
}
// 初始化
document.addEventListener("DOMContentLoaded", (event) => {
    document.getElementById("back_bottom").style.display = "none";
    const show_channel_name = document.getElementById("channel");
    // 房间获取
    fetch("/chat/get_channels")
        .then((response) => response.json())
        .then((data) => {
            const channels_list = document.getElementById("channel_list");
            for (const channel of data.channels) {
                const list_node = document.createElement("li");
                list_node.textContent = channel.channel_name + "频道";
                list_node.onclick = () => {
                    show_channel_name.textContent = channel.channel_name;
                    clear_input();
                    join_channel(channel.namespace);
                    document.getElementById("back_bottom").style.display =
                        "none";
                };
                channels_list.appendChild(list_node);
            }
        })
        .catch((error) => {
            console.log(error);
        });
    join_channel("public");
    show_channel_name.textContent = "公共";

    // 回到底部按钮显示
    msgWindowElement.onscroll = function () {
        const currentHeight = msgWindowElement.scrollTop;
        const maxScrollHeight =
            msgWindowElement.scrollHeight - msgWindowElement.clientHeight;

        // 滚动条距离底部超过300px就显示
        if (maxScrollHeight - currentHeight > 300) {
            document.getElementById("back_bottom").style.display = "block";
        } else {
            document.getElementById("back_bottom").style.display = "none";
        }
    };

    // 回到底部按钮功能
    window.scrollToBottomOfElement = function (elementId) {
        const element = document.getElementById(elementId);
        if (!element) {
            console.log("Element with ID " + elementId + " not found.");
            return;
        }

        const maxScrollTop = element.scrollHeight - element.clientHeight;
        let currentScrollTop = element.scrollTop;
        let speed =
            (maxScrollTop - currentScrollTop) / 10 > 100
                ? (maxScrollTop - currentScrollTop) / 10
                : 100;

        function scrollStep() {
            element.scrollTop += speed;
            currentScrollTop = element.scrollTop;

            if (currentScrollTop < maxScrollTop) {
                setTimeout(scrollStep, 30);
            }
        }

        scrollStep();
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
    if (my_socket != null && my_socket.socket.connected) {
        my_socket.socket.disconnect();
    }
    msgWindowElement.innerHTML = "";
    my_socket = new SocketIo(channel);
    input.focus();
}

// 文字发送处理
window.send = function () {
    // 消息不为空才会发送到后端
    if (!my_socket.socket.connected || !input.value.trim()) return;
    if (input.value.length > maxInputCharNum) {
        alert("字数超出限制");
        return;
    }
    const data = {
        send_type: inputTextMsgMode.mode ? "code" : "text",
        message: input.value,
        quote_msg_id: input.quoteMessageId,
    };
    my_socket.send(JSON.stringify(data));
    clear_input();
    inputCharNumElement.textContent = `字数: 0/${maxInputCharNum}`;
};

function uploadMedia(fileType, file) {
    const formData = new FormData();
    formData.append(fileType, file); // 添加文件对象
    fetch("/chat/upload_media", {
        method: "POST",
        body: formData,
    })
        .then((response) => response.json())
        .then(function (url_filename) {
            const data = {
                send_type: fileType,
                f_filename: url_filename,
                o_filename: file.name,
            };
            my_socket.sendMedia(JSON.stringify(data));
        })
        .catch(function (error) {
            console.error("媒体上传失败：", error);
        });
}
// 图片发送处理
document.getElementById("imageInput").addEventListener("change", function () {
    const file = this.files[0]; // 获取选择的文件对象
    if (file) {
        uploadMedia("img", file);
    }
    this.value = "";
});

// 文件发送处理
document.getElementById("fileInput").addEventListener("change", function () {
    const file = this.files[0]; // 获取选择的文件对象
    if (file) {
        uploadMedia("file", file);
    }
    this.value = "";
});

class SocketIo {
    constructor(channel) {
        this.channel = channel;
        this.url = "/chat/channel/" + channel;
        this.socket = io.connect(this.url);
        this.statusElement = document.getElementById("websocket_status");
        this.onlineListElement = document.getElementById("chat_online_list");
        this.socket.on("connect", () => {
            // 官方不建议在这里写代码
        });
        this.socket.on("disconnect", (msg) => {
            console.log(msg);
            document
                .getElementById("msg_in")
                .setAttribute("readonly", "readonly");
            document.getElementById("input_num").textContent = defaultInputChar;
            this.onlineListElement.innerHTML = "";
            this.statusElement.style.color = "red";
            this.statusElement.textContent = "断开连接";
        });
        this.socket.on("error", (response) => {
            switch (response) {
                case "no_permission":
                    response = "权限不足";
                    break;
                case "account_ban":
                    response = "账号封禁中";
                    break;
                case "invalid_ip":
                    response = "非法ip";
                    break;
                default:
                    response = "连接失败";
            }
            this.statusElement.style.color = "red";
            this.statusElement.textContent = response;
            this.addSystemMsgEntity(response);
        });
        this.socket.on("join", () => {
            document.getElementById("msg_in").removeAttribute("readonly");
            this.statusElement.style.color = "green";
            this.statusElement.textContent = "正常";
        });
        this.socket.on("system_notifications", (msg) => {
            this.addSystemMsgEntity(msg);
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
        this.socket.on("history_messages", (history_messages) => {
            for (let msg of history_messages) {
                this.addUserMsgEntity(msg);
            }
            this.addSystemMsgEntity("以上是历史消息");
            msgWindowElement.scrollTop = msgWindowElement.scrollHeight;
        });
        this.socket.on("message", (msg) => {
            this.addUserMsgEntity(msg);
        });
    }
    makeUserMsg(message) {
        let msgElement = null;
        switch (message.msg_type) {
            case "text":
                msgElement = new TextMsg(message);
                break;
            case "code":
                msgElement = new CodeMsg(message);
                break;
            case "img":
                msgElement = new ImgMsg(message);
                break;
            case "file":
                msgElement = new FileMsg(message);
                break;
            default:
                msgElement = new TextMsg(message);
        }
        return msgElement;
    }
    addSystemMsgEntity(message) {
        const msgElement = new SysMsg(message);
        msgWindowElement.appendChild(msgElement.container);
    }
    addUserMsgEntity(message) {
        message = JSON.parse(message);
        const msgElement = this.makeUserMsg(message);
        msgWindowElement.appendChild(msgElement.container);
    }
    send(data) {
        this.socket.emit("message", data);
    }
    sendMedia(data) {
        this.socket.emit("media", data);
    }
}

class SysMsg {
    constructor(msg) {
        const sender = document.createElement("p");
        sender.classList.add("msg_system");
        sender.textContent = "系统：" + msg;

        this.container = document.createElement("div");
        this.container.classList.add("msg");
        this.container.appendChild(sender);
    }
}

class Msg {
    constructor(msg) {
        const senderIp = document.createElement("span");
        senderIp.classList.add("msg_send_time");
        senderIp.textContent = "(" + msg.sender_ip + ")";

        const reply = document.createElement("a");
        reply.classList.add("msg_send_time");
        reply.classList.add("msg_reply");
        reply.textContent = "回复";

        const send_time = document.createElement("span");
        send_time.classList.add("msg_send_time");
        send_time.textContent = timestampToTime(msg.send_time);

        const sender = document.createElement("p");
        sender.classList.add("msg_sender");
        sender.textContent = msg.sender;
        sender.appendChild(senderIp);
        sender.appendChild(send_time);
        sender.appendChild(reply);

        reply.addEventListener("click", function () {
            clear_input_quto_msg();
            input.focus();
            input.quoteMessageId = msg.uuid;
            quotoMsgElement.style.display = "block";
            const qMsg = document.createElement("p");
            qMsg.style.display = "inline";
            qMsg.textContent = msg.sender + " : ";
            if (msg.msg_type === "img" || msg.msg_type === "file") {
                qMsg.textContent += "图片/文件";
            } else {
                qMsg.textContent += msg.data.slice(0, 10) + "...";
            }

            quotoMsgElement.appendChild(qMsg);
            const undo = document.createElement("p");
            undo.classList.add("undo");
            undo.textContent = "取消引用";
            undo.style.display = "inline";
            quotoMsgElement.appendChild(undo);
            undo.onclick = () => {
                clear_input_quto_msg();
            };
        });

        this.container = document.createElement("div");
        this.container.classList.add("msg");
        this.container.appendChild(sender);
        this.container.setAttribute("id", msg.uuid);

        if (msg.msg_type === "text" || msg.msg_type === "code") {
            const quoteMsgId = msg.quote_msg_id;
            if (quoteMsgId) {
                const old_msg = document.getElementById(quoteMsgId);
                if (old_msg == null) {
                    const lostMSg = document.createElement("div");
                    lostMSg.classList.add("msg");
                    lostMSg.style.backgroundColor = "rgba(255, 0, 0, 0.1)";
                    lostMSg.style.borderRadius = "10px";
                    lostMSg.textContent = "被引用的消息太久远，无法显示";
                    this.container.appendChild(lostMSg);
                } else {
                    const clone = old_msg.cloneNode(true);
                    clone.style.backgroundColor = "rgba(0, 0, 0, 0.05)";
                    clone.style.borderRadius = "10px";
                    clone.id = "";
                    function remove_replay() {
                        const msgSenders =
                            clone.getElementsByClassName("msg_sender");
                        for (let i = 0; i < msgSenders.length; i++) {
                            const aTags =
                                msgSenders[i].getElementsByTagName("a");
                            while (aTags.length > 0) {
                                aTags[0].parentNode.removeChild(aTags[0]);
                            }
                        }
                    }
                    const sub = clone.getElementsByClassName("msg");
                    if (sub.length != 0) {
                        clone.removeChild(sub[0]);
                    }
                    remove_replay();
                    this.container.appendChild(clone);
                }
            }
        }
    }
}

class TextMsg extends Msg {
    constructor(msg) {
        super(msg);

        const text = document.createElement("p");
        text.classList.add("text");
        text.style.whiteSpace = "pre";
        text.textContent = msg.data;
        this.container.appendChild(text);
    }
}

class CodeMsg extends Msg {
    constructor(msg) {
        super(msg);
        const codeBlock = document.createElement("div");
        codeBlock.classList.add("msg_code");
        codeBlock.style.whiteSpace = "pre";
        codeBlock.textContent = msg.data;
        const copyButton = document.createElement("button");
        copyButton.classList.add("copy_button");
        copyButton.style.position = "absolute";
        copyButton.style.top = "10px";
        copyButton.style.right = "10px";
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
        const codeBox = document.createElement("div");
        codeBox.style.position = "relative";
        codeBox.appendChild(codeBlock);
        codeBox.appendChild(copyButton);
        this.container.appendChild(codeBox);
    }
}

class ImgMsg extends Msg {
    constructor(msg) {
        super(msg);

        const img = document.createElement("img");
        img.src = "../static/chat_tmp/img/" + msg.f_filename;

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
        fileName.textContent = msg.o_filename;

        const file_show = document.createElement("div");
        file_show.classList.add("file_show");
        file_show.appendChild(svg);
        file_show.appendChild(fileName);

        const a_svg = document.createElement("img");
        a_svg.classList.add("a_svg");
        a_svg.src = "../static/svg/icon_download.svg";

        const a = document.createElement("a");
        a.href = "/chat/download_media/" + msg.f_filename;
        a.appendChild(a_svg);
        const fileBox = document.createElement("div");
        fileBox.classList.add("msg_file");
        fileBox.appendChild(file_show);
        fileBox.appendChild(a);

        this.container.appendChild(fileBox);
    }
}
