async function handleSubmit(formId, url, targetElementId, messageProperty) {
    // 表单的id，url，返回消息容器的id，后端发来的消息的键叫什么
    document
        .getElementById(formId)
        .addEventListener("submit", async function (event) {
            event.preventDefault();
            let formData = new FormData(this);
            fetch(url, {
                method: "POST",
                body: formData,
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
