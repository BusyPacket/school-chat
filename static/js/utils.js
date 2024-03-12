// 获取用户信息

var userInfo = {};
async function getUserInfo() {
    try {
        const response = await fetch("/get_userinfo");
        if (response.ok) {
            const data = await response.json();
            userInfo = data;
            // return userInfo;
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

// 获取 "14:05" 类的时间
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
