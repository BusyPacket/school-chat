// 资源站tag切换
const searchTag = document.getElementsByName("resource-radio");
const resourceList = document.getElementById("resource-box");
let fileNameList = [];
let percentage = 0;

function fetchTag(value) {
    const formData = new FormData();
    formData.append("type", value);
    fetch("/cloud_resource", {
        method: "POST",
        body: formData,
    })
        .then((response) => response.json())
        .then((data) => {
            resourceList.innerHTML = "";
            if (data["msg"].length == 0) {
                const container = document.createElement("p");
                container.textContent = "没有找到该类型的资源qwq";
                resourceList.appendChild(container);
            }
            for (let item of data["msg"]) {
                const container = document.createElement("li");
                container.classList.add("item");

                const img = document.createElement("div");
                const title = document.createElement("h3");
                const size = document.createElement("p");
                const a = document.createElement("a");
                title.textContent = item["name"];
                size.textContent = item["size"];
                img.classList.add("vimg");
                title.appendChild(size);
                a.href = item["path"];
                a.download = item["name"];
                const a_svg = document.createElement("img");
                a_svg.classList.add("a_svg");
                a_svg.src = "../static/svg/icon_download.svg";
                a.appendChild(a_svg);
                container.appendChild(img);
                container.appendChild(title);
                container.appendChild(a);
                resourceList.appendChild(container);
            }
        })
        .catch((error) => console.error("Error:", error));
}
fetchTag("setup");
searchTag.forEach((radio) => {
    radio.addEventListener("change", () => {
        fetchTag(radio.value);
    });
});

// 侧边栏选择切换
const cloudModeShow = document.getElementById("cloud-mode-show");
const cloudModeResource = document.getElementById("cloud-mode-resource");
const cloudModePrivate = document.getElementById("cloud-mode-private");
const resourceStationArea = document.getElementById("resource-station");
const privateStorageArea = document.getElementById("private-storage");

document.addEventListener("DOMContentLoaded", function () {
    cloudModeShow.textContent = "资源站";
});
function reloadFileList() {
    fetch("/cloud_private_list", {
        method: "GET",
    })
        .then((response) => response.json())
        .then((data) => {
            const fileList = document.getElementById("file-list");
            fileList.innerHTML = "";
            const max_size = data["max_size"];
            const use_size = data["use_size"];
            percentage = use_size / max_size;
            Math.round(percentage * 100) / 100;
            percentage = percentage.toFixed(2);
            const percentageE = document.getElementById("use-percentage");
            percentageE.textContent = "已使用" + percentage * 100 + "%";
            const show_disk_info = document.getElementById("disk-capacity");
            show_disk_info.textContent =
                use_size.toFixed(2) + "GB/" + max_size + "GB";

            const showUse = document.getElementById("show-use-capacity");
            const showNotuse = document.getElementById("show-notuse-capacity");
            showUse.style.flex = use_size.toFixed(2) * 100;
            showNotuse.style.flex = max_size * 100;
            fileNameList = [];
            if (data["files_list"].length == 0) {
                const container = document.createElement("p");
                container.textContent = "你在云端还没有文件，快上传一个试试吧";
                fileList.appendChild(container);
            }
            for (let item of data["files_list"]) {
                const container = document.createElement("li");
                const fileInfo = document.createElement("div");
                const buttonArea = document.createElement("div");
                const title = document.createElement("div");
                const fileSize = document.createElement("div");
                const uploadDate = document.createElement("div");
                const iconDel = document.createElement("img");
                const iconDownload = document.createElement("a");
                const a_svg = document.createElement("img");
                // 内容
                title.textContent = "文件名称：" + item["name"];
                fileNameList.push(item["name"]);
                fileSize.textContent = "文件大小：" + item["size"];
                uploadDate.textContent =
                    "上传日期：" + timestampToDate(item["ctime"]);
                const url =
                    "/cloud_private/download/" +
                    encodeURIComponent(item["name"]);
                iconDownload.href = url;
                a_svg.src = "../static/svg/icon_download.svg";
                iconDel.src = "../static/svg/icon_del.svg";
                // class

                fileInfo.classList.add("file-info");
                title.classList.add("title");
                fileSize.classList.add("file-size");
                uploadDate.classList.add("upload-date");
                buttonArea.classList.add("button-area");
                container.classList.add("item");
                // 删除
                iconDel.addEventListener("click", function () {
                    const userChoice = window.confirm(
                        "这个是一个不可恢复的操作，你真的要删除这个文件吗！"
                    );
                    if (userChoice) {
                        const url =
                            "/cloud_private/delete/" +
                            encodeURIComponent(item["name"]);
                        fetch(url, {
                            method: "GET",
                        }).then((data) => {
                            reloadFileList();
                        });
                    }
                });
                // 部署
                fileInfo.appendChild(title);
                fileInfo.appendChild(fileSize);
                fileInfo.appendChild(uploadDate);
                buttonArea.appendChild(iconDel);
                iconDownload.appendChild(a_svg);
                buttonArea.appendChild(iconDownload);
                container.appendChild(fileInfo);
                container.appendChild(buttonArea);
                fileList.appendChild(container);
            }
        })
        .catch((error) => console.error("Error:", error));
}
// 监听

cloudModeResource.addEventListener("click", function () {
    privateStorageArea.style.display = "none";
    resourceStationArea.style.display = "block";
    cloudModeShow.textContent = "资源站";
});
cloudModePrivate.addEventListener("click", function () {
    resourceStationArea.style.display = "none";
    privateStorageArea.style.display = "block";
    cloudModeShow.textContent = "私人盘";
    reloadFileList();
});
const reloadButton = document.getElementById("reload-list");
reloadButton.addEventListener("click", function () {
    reloadFileList();
});

// 通用函数，用于绑定一个按钮点击事件到一个隐藏的input元素
function bindButtonToInputById(buttonId, inputId) {
    const button = document.getElementById(buttonId);
    const input = document.getElementById(inputId);
    button.addEventListener("click", function () {
        if (percentage >= 1) {
            alert("网盘空间已满");
        } else {
            input.click();
        }
    });
}

// 绑定按钮点击事件到对应的input元素
bindButtonToInputById("uploadButton", "fileInput");

document.getElementById("fileInput").addEventListener("change", function () {
    const file = this.files[0]; // 获取选择的文件对象
    const result = fileNameList.indexOf(file.name);
    if (file && result === -1) {
        const formData = new FormData();
        formData.append("file", file);
        fetch("/cloud_private/upload", {
            method: "POST",
            body: formData,
        })
            .then((response) => response.json())
            .then((data) => {
                alert(data["msg"]);
                reloadFileList();
            });
    } else {
        alert("文件名重复");
    }

    // 清空input元素的值
    this.value = "";
});
