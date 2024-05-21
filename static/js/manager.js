// 编辑用户模块根据radio值改变input样式
const modifyUserRadioElements = document.getElementsByName("edit-user-radio");
let valueInput = document.getElementById("editUserValueInput");
modifyUserRadioElements.forEach((radio) => {
    radio.addEventListener("change", () => {
        if (radio.value === "username") {
            valueInput.setAttribute("type", "text");
            valueInput.setAttribute("placeholder", "新用户名");
        } else if (radio.value === "password") {
            valueInput.setAttribute("type", "password");
            valueInput.setAttribute("placeholder", "新密码");
        } else if (radio.value === "state") {
            valueInput.setAttribute("type", "text");
            valueInput.setAttribute("placeholder", "输入0（禁用）或1（启用）");
        } else if (radio.value === "admin") {
            valueInput.setAttribute("type", "text");
            valueInput.setAttribute("placeholder", "输入0（禁用）或1（启用）");
        } else if (radio.value === "groups") {
            valueInput.setAttribute("type", "text");
            valueInput.setAttribute("placeholder", "英文逗号隔开，不要有空格");
        } else {
            console.log("在编辑用户中出现未知的radio类型");
        }
    });
});

function handleTableData(data, tableID) {
    const table = document.getElementById(tableID);
    table.innerHTML = "";
    // 制作表头
    const tr = document.createElement("tr");
    for (let key in data[0]) {
        const td = document.createElement("td");
        td.textContent = key;
        td.style.fontWeight = "bold";
        tr.appendChild(td);
    }
    table.appendChild(tr);
    // 插入内容
    data.forEach((info) => {
        if (info) {
            const tr = document.createElement("tr");
            data = handleUserInfo(info);
            for (let j in info) {
                const td = document.createElement("td");
                td.innerText = info[j];
                tr.appendChild(td);
            }
            table.appendChild(tr);
        }
    });
    if (data.length < userTableListener.queryStep) {
        const td = document.createElement("td");
        td.innerText = "到达了世界的尽头~";
        td.setAttribute("style", "text-align: center");

        const tr = document.createElement("tr");
        tr.appendChild(td);
        table.appendChild(tr);
    }
}

window.lastUser = function () {
    const formData = new FormData();
    formData.append("form_type", "queryUserTableLast");
    formData.append("length", userTableListener.queryStep);

    fetch("/manager/user", {
        method: "POST",
        body: formData,
    })
        .then((response) => response.json())
        .then((data) => {
            handleTableData(data, "user-list");
        })
        .catch((error) => console.error("Error:", error));
};
// 查询table
function TableEventListener(
    url,
    formType,
    tableId,
    tablePageEle,
    buttonUp,
    buttonDn
) {
    this.url = url;
    this.formType = formType;
    this.tableId = tableId;
    this.tablePage = 1;
    this.tablePageElement = document.getElementById(tablePageEle);
    this.tablePageMax = false;
    this.upButton = document.getElementById(buttonUp);
    this.dnButton = document.getElementById(buttonDn);
    this.queryStart = 0;
    this.queryStep = 10; // 一次性查询多少条数据
    document.getElementById("last_user_info").textContent = this.queryStep;
    this.initialize = function () {
        this.queryTable();
        this.tablePageElement.textContent = this.tablePage;
    };
    const self = this; // 保存对当前对象的引用
    document.addEventListener("DOMContentLoaded", function () {
        self.initialize(); // 在DOM加载完成后运行初始化逻辑
    });
    this.addEventListeners = function () {
        this.upButton.addEventListener("click", () => {
            if (!this.tablePageMax) {
                this.queryStart += 5;
                this.queryTable();
                this.tablePage++;
                this.tablePageElement.textContent = this.tablePage;
            }
        });
        this.dnButton.addEventListener("click", () => {
            if (this.tablePage > 1) {
                this.queryStart -= 5;
                this.queryTable();
                this.tablePage--;
                this.tablePageMax = false;
                this.tablePageElement.textContent = this.tablePage;
            }
        });
    };
    this.queryTable = function () {
        const formData = new FormData();
        formData.append("form_type", this.formType);
        formData.append("start", this.queryStart);
        formData.append("length", this.queryStep);
        fetch(url, {
            method: "POST",
            body: formData,
        })
            .then((response) => response.json())
            .then((data) => {
                result = handleTableData(data, this.tableId);
                if (result == "max") {
                    this.tablePageMax = true;
                }
            })
            .catch((error) => console.error("Error:", error));
    };
}

function init_userTableListener() {
    userTableListener = new TableEventListener(
        "/manager/user",
        "queryUserTable",
        "user-list",
        "user-list-page",
        "queryUserTable-up",
        "queryUserTable-dn"
    );
    userTableListener.addEventListeners();
}

let userTableListener = new TableEventListener(
    "/manager/user",
    "queryUserTable",
    "user-list",
    "user-list-page",
    "queryUserTable-up",
    "queryUserTable-dn"
);
userTableListener.addEventListeners();

const channelTableListener = new TableEventListener(
    "/manager/channel",
    "queryChannelTable",
    "channel-table",
    "channel-page",
    "channel-button-up",
    "channel-button-dn"
);
channelTableListener.addEventListeners();

const issueTableListener = new TableEventListener(
    "/manager/issue",
    "queryIssueTable",
    "issue-table",
    "issue-page",
    "issue-button-up",
    "issue-button-dn"
);
issueTableListener.addEventListeners();
