// 获取用户信息
let userInfo = {};
async function getUserInfo() {
    try {
        const response = await fetch("/get_userinfo");
        if (response.ok) {
            const data = await response.json();
            userInfo = data;
        } else {
            throw new Error("未登录");
        }
    } catch (error) {
        console.log(error);
    }
}

// svg
function fetchAndSetIcon(iconFileName, className, fallbackText) {
    // 文件名，类名，失败时页面显示的文字
    fetch(`/static/svg/${iconFileName}`)
        .then((response) => {
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.text();
        })
        .then((svg) => {
            const container = document.getElementsByClassName(className);
            for (let i = 0; i < container.length; i++) {
                container[i].innerHTML = svg;
            }
        })
        .catch((error) => {
            console.log("Fetch failed: ", error);
            const container = document.getElementsByClassName(className);
            for (let i = 0; i < container.length; i++) {
                container[i].textContent = fallbackText;
                container[i].style.cursor = "pointer";
            }
        });
}

// 时间戳转 "14:05" 类的短时间
function timestampToTime(timestamp) {
    let date = new Date(timestamp * 1000); // 获取小时和分钟
    let hours = date.getHours(); // 获取小时（0-23）
    let minutes = date.getMinutes(); // 获取分钟（0-59）

    // 如果你需要确保时间是两位数，可以添加前导零
    hours = hours.toString().padStart(2, "0");
    minutes = minutes.toString().padStart(2, "0");

    // 构建格式化的时间字符串，例如 "14:05"
    return hours + ":" + minutes;
}

// 时间戳转 "2024-03-17 19:19:20" 类的长时间
function timestampToDate(timestamp) {
    if (timestamp) {
        // 如果时间戳长度是10，那么就乘以1000转换为毫秒单位
        if (timestamp.toString().length === 10) {
            timestamp = timestamp * 1000;
        }

        var date = new Date(timestamp); // 参数需要毫秒数
        Y = date.getFullYear() + "-";
        M = (date.getMonth() + 1).toString().padStart(2, "0") + "-";
        D = date.getDate().toString().padStart(2, "0") + " ";
        h = date.getHours().toString().padStart(2, "0") + ":";
        m = date.getMinutes().toString().padStart(2, "0") + ":";
        s = date.getSeconds().toString().padStart(2, "0");
        date = Y + M + D + h + m + s;
        return date;
    } else {
        return "从未登录";
    }
}

// humanreadable 用户信息
function handleUserInfo(userInfo) {
    for (let i in userInfo) {
        if (i === "状态") {
            if (userInfo[i] === 1) {
                userInfo[i] = "启用";
            } else if (userInfo[i] === 0) {
                userInfo[i] = "禁用";
            } else {
                userInfo[i] = "错误";
            }
        } else if (i === "最后登录时间" || i === "提交时间") {
            userInfo[i] = timestampToDate(userInfo[i]);
        }
    }
    return userInfo;
}

// 侧边栏响应式
let menu_display = false;
const left_menu = document.getElementById("left_menu");
const menu_button = document.getElementById("menu_display_button");
if (menu_button) {
    menu_button.addEventListener("click", function () {
        menu_display = !menu_display;
        if (menu_display) {
            menu_button.style.backgroundColor = "rgba(0, 0, 0, 0.1)";
            left_menu.style.display = "flex";
        } else {
            menu_button.style.backgroundColor = "rgba(0, 0, 0, 0)";
            left_menu.style.display = "none";
        }
    });
}

function handleMediaQueryChange(e) {
    if (menu_button) {
        // 获取所有类名为'left'的div元素
        const divs = document.querySelectorAll(".left");

        // 根据媒体查询结果设置display属性
        if (e.matches) {
            // 如果屏幕宽度大于768px，设置display为block
            divs.forEach((div) => {
                div.style.display = "flex";
            });
        } else {
            // 如果屏幕宽度不大于768px，可以选择设置为其他display值或者不处理
            divs.forEach((div) => {
                div.style.display = "none"; // 或者保持原有样式
                menu_display = false;
                menu_button.style.backgroundColor = "rgba(0, 0, 0, 0)";
            });
        }
    }
}
// 设置媒体查询条件
const mediaQuery = window.matchMedia("(min-width: 900px)");
// 初始检查
handleMediaQueryChange(mediaQuery);
// 监听媒体查询状态变化
mediaQuery.addEventListener("change", handleMediaQueryChange);

// 表单提交
function displayDataAtFormTop(formId, data) {
    data = handleUserInfo(data);
    const form = document.getElementById(formId);
    const tips = form.querySelector("p");
    function show(data, tips) {
        Object.entries(data).forEach(([key, value]) => {
            const p = document.createElement("p");
            p.textContent = `${key}: ${value}`;
            tips.appendChild(p);
            p.style.color = "red";
        });
    }
    if (tips) {
        tips.innerHTML = "";
        show(data, tips);
    } else {
        const tips = document.createElement("p");
        show(data, tips);
        form.insertBefore(tips, form.firstChild);
    }
}

function formSubmit(url, formId, formType, callback = null) {
    // url，例如 /index
    // formId，表单的id
    // formType，表单传输的内容
    // callback，回调函数，可选
    document
        .getElementById(formId)
        .addEventListener("submit", function (event) {
            event.preventDefault();
            const formData = new FormData(this);
            formData.append("form_type", formType);
            fetch(url, {
                method: "POST",
                body: formData,
            })
                .then((response) => response.json())
                .then((data) => {
                    if (callback) {
                        callback(data);
                    } else {
                        displayDataAtFormTop(formId, data);
                    }
                })
                .catch((error) => {
                    console.error("Error:", error);
                });
        });
}
