// 获取用户信息

var userInfo = {};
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
        var date = new Date(timestamp * 1000); // 参数需要毫秒数，所以这里将秒数乘于 1000
        Y = date.getFullYear() + "-";
        M =
            (date.getMonth() + 1 < 10
                ? "0" + (date.getMonth() + 1)
                : date.getMonth() + 1) + "-";
        D = date.getDate() + " ";
        h = date.getHours() + ":";
        m = date.getMinutes() + ":";
        s = date.getSeconds();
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
