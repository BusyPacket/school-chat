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

// 新代码
async function ajaxFormSubmit(url, formId, formType) {
    // url，例如 /index
    // formId，表单的id，例如form-query-user-table
    // formType，表单传输的内容，例如 form-query-user
    document
        .getElementById(formId)
        .addEventListener("submit", async function (event) {
            event.preventDefault();
            const formData = new FormData(this);
            formData.append("form_type", formType);
            fetch(url, {
                method: "POST",
                body: formData,
            })
                .then((response) => response.json())
                .then((data) => {
                    displayDataAtFormTop(formId, data);
                })
                .catch((error) => {
                    console.error("Error:", error);
                });
        });
}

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
