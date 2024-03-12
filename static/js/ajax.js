// Ajax返回，并加密密码部分
// 在HTML中，表单提交的默认行为是刷新页面。如果你使用Ajax来提交表单，你需要阻止这个默认行为
async function handleSubmit(formId, url, targetElementId, messageProperty) {
    // 表单的id，url，返回消息容器的id，后端发来的消息的键叫什么
    document
        .getElementById(formId)
        .addEventListener("submit", async function (event) {
            event.preventDefault();

            // 克隆一个新的FormData，以便我们可以修改它而不影响原始表单
            let formData = new FormData(this);
            let modifiedFormData = new FormData();

            // 遍历FormData，找到type为password的input并加密它们的值
            // 遍历FormData，找到type为password的input并加密它们的值
            for (let [key, value] of formData.entries()) {
                let inputElement = document.querySelector(
                    `#${formId} input[name="${key}"]`
                );
                if (inputElement && inputElement.type === "password") {
                    // 使用SHA-256加密密码
                    value = await sha256(value);
                }
                modifiedFormData.append(key, value);
            }

            // 使用修改后的FormData发送请求
            fetch(url, {
                method: "POST",
                body: modifiedFormData,
            })
                .then((response) => response.json())
                .then((data) => {
                    var targetElement =
                        document.getElementById(targetElementId);
                    targetElement.textContent = data[messageProperty];
                    if (data[messageProperty] === "success") {
                        window.location.href = "/index"; // 如果返回 True，执行页面跳转
                    }
                })
                .catch((error) => console.error("Error:", error));
        });
}

// SHA-256加密函数
async function sha256(message) {
    // // 将字符串转换为Uint8Array
    // const msgBuffer = new TextEncoder().encode(message);
    // // 加密
    // const hashBuffer = await crypto.subtle.digest("SHA-256", msgBuffer);
    // // 转换为十六进制字符串
    // const hashArray = Array.from(new Uint8Array(hashBuffer));
    // const hashHex = hashArray
    //     .map((b) => b.toString(16).padStart(2, "0"))
    //     .join("");
    // return hashHex;
    return message;
    // 非TLS连接用不了加密模块，我都TLS了还加密啥？谷歌
}
