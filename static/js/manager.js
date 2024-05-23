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

class TableRendering {
    constructor(boxId, rootUrl) {
        this.maxBoxElement = document.getElementById(boxId);
        this.tableElement = document.createElement("table");
        this.buttonAreaElement = document.createElement("div");
        this.buttonAreaElement.classList.add("pg-swap");
        this.queryLeftElement = document.createElement("button");
        this.queryRightElement = document.createElement("button");
        this.rootUrl = rootUrl;
        this.tablePage = 1;
        this.tablePageMax = false;
        this.queryStart = 0;
        this.queryStep = 10;
        this.tableMaxHeight = 0;

        document.addEventListener("DOMContentLoaded", () => {
            this.initialize(); // 在DOM加载完成后运行初始化逻辑
        });
    }
    makeButtonArea() {
        const refreshElement = document.createElement("button");
        refreshElement.textContent = "刷新";

        this.queryLeftElement.innerHTML = "&lt;";
        this.queryLeftElement.style.display = "none";

        const pageElement = document.createElement("span");
        this.setPageElementTextContent = (page) => {
            pageElement.textContent = "第" + page + "页";
        };
        this.setPageElementTextContent(this.tablePage);

        this.queryRightElement.innerHTML = "&gt;";

        const queryLastElement = document.createElement("button");
        queryLastElement.textContent = "最后";

        this.buttonAreaElement.appendChild(refreshElement);
        this.buttonAreaElement.appendChild(this.queryLeftElement);
        this.buttonAreaElement.appendChild(pageElement);
        this.buttonAreaElement.appendChild(this.queryRightElement);
        this.buttonAreaElement.appendChild(queryLastElement);

        refreshElement.addEventListener("click", () => {
            this.fetchData("/query_list", this.makeSendData());
        });

        this.queryLeftElement.addEventListener("click", () => {
            if (this.tablePage > 1) {
                this.queryStart -= this.queryStep;
                this.fetchData("/query_list", this.makeSendData());
                this.tablePage--;
                this.tablePageMax = false;

                this.setPageElementTextContent(this.tablePage);
                if (this.tablePage == 1) {
                    this.queryLeftElement.style.display = "none";
                }
            }
        });

        this.queryRightElement.addEventListener("click", () => {
            if (!this.tablePageMax) {
                this.queryStart += this.queryStep;
                this.fetchData("/query_list", this.makeSendData());
                this.tablePage++;
                this.setPageElementTextContent(this.tablePage);
                this.queryLeftElement.style.display = "block";
            }
        });

        queryLastElement.addEventListener("click", () => {
            this.fetchData("/query_list_last", this.makeSendData());
        });

        this.maxBoxElement.appendChild(this.buttonAreaElement);
    }
    removeButtonArea() {
        if (this.buttonAreaElement) {
            this.maxBoxElement.removeChild(this.buttonAreaElement);
            this.buttonAreaElement = null;
        } else {
            console.log("Button area does not exist.");
        }
    }
    initialize() {
        this.maxBoxElement.appendChild(this.tableElement);
        this.makeButtonArea();
        this.fetchData("/query_list", this.makeSendData());
    }
    makeSendData() {
        const formData = new FormData();
        formData.append("start", this.queryStart);
        formData.append("length", this.queryStep);
        return formData;
    }
    fetchData(subUrl, sendData) {
        fetch(this.rootUrl + subUrl, {
            method: "POST",
            body: sendData,
        })
            .then((response) => response.json())
            .then((data) => {
                this.refreshTable(data);
            })
            .catch((error) => console.error("Error:", error));
    }
    refreshTable(data) {
        this.tableElement.innerHTML = "";
        if (data.length == 0) {
            const td = document.createElement("td");
            td.style.textAlign = "center";
            td.textContent = "查询结果为空";
            const tr = document.createElement("tr");
            tr.appendChild(td);
            this.tableElement.appendChild(tr);
            // this.removeButtonArea();
            this.buttonAreaElement.innerHTML = "";
            return;
        }

        let columnNum = 0;
        this.makeTableHead = () => {
            const tr = document.createElement("tr");
            for (let key in data[0]) {
                columnNum += 1;
                const td = document.createElement("td");
                td.style.fontWeight = "bold";
                td.textContent = key;
                tr.appendChild(td);
            }
            this.tableElement.appendChild(tr);
        };
        this.makeTableBody = () => {
            for (let info of data) {
                info = handleUserInfo(info);
                const tr = document.createElement("tr");
                for (let text in info) {
                    const td = document.createElement("td");
                    td.textContent = info[text];
                    tr.appendChild(td);
                }
                this.tableElement.appendChild(tr);
            }
            if (data.length < this.queryStep) {
                const height =
                    (this.tableMaxHeight / this.queryStep) *
                    (this.queryStep - data.length - 1);
                const td = document.createElement("td");

                td.style.textAlign = "center";
                td.style.height = height + "px";

                td.colSpan = columnNum;
                td.textContent = "到达了世界的尽头~";

                const tr = document.createElement("tr");
                tr.appendChild(td);
                this.tableElement.appendChild(tr);
                this.tablePageMax = true;
                this.queryRightElement.style.display = "none";
            } else {
                this.queryRightElement.style.display = "block";
            }
        };
        this.makeTableHead();
        this.makeTableBody();
        const height = this.tableElement.clientHeight;
        if (height > this.tableMaxHeight) {
            this.tableMaxHeight = height;
        }
    }
}
class UserTableRendering extends TableRendering {
    constructor(boxId, rootUrl) {
        super(boxId, rootUrl);
    }
    makeButtonArea() {
        this.queryLeftElement.innerHTML = "&lt;";
        this.queryLeftElement.style.display = "none";

        const pageElement = document.createElement("span");
        this.setPageElementTextContent = (page) => {
            pageElement.textContent = "第" + page + "页";
        };
        this.setPageElementTextContent(this.tablePage);

        this.queryRightElement.innerHTML = "&gt;";

        this.buttonAreaElement.appendChild(this.queryLeftElement);
        this.buttonAreaElement.appendChild(pageElement);
        this.buttonAreaElement.appendChild(this.queryRightElement);

        this.queryLeftElement.addEventListener("click", () => {
            if (this.tablePage > 1) {
                this.queryStart -= this.queryStep;
                this.fetchData("/fuzzy_query_user", this.makeSendData());
                this.tablePage--;
                this.tablePageMax = false;

                this.setPageElementTextContent(this.tablePage);
                if (this.tablePage == 1) {
                    this.queryLeftElement.style.display = "none";
                }
            }
        });

        this.queryRightElement.addEventListener("click", () => {
            if (!this.tablePageMax) {
                this.queryStart += this.queryStep;
                this.fetchData("/fuzzy_query_user", this.makeSendData());
                this.tablePage++;
                this.setPageElementTextContent(this.tablePage);
                this.queryLeftElement.style.display = "block";
            }
        });
        this.maxBoxElement.appendChild(this.buttonAreaElement);
    }

    makeSendData() {
        const formData = new FormData();
        formData.append("username", this.username);
        formData.append("start", this.queryStart);
        formData.append("length", this.queryStep);
        return formData;
    }
    initialize(username) {
        this.maxBoxElement.innerHTML = "";
        this.maxBoxElement.appendChild(this.tableElement);
        this.makeButtonArea();
        this.username = username;
    }
}

const queryUserList = new TableRendering("queryUserList", "/manager/user");
const queryChannelList = new TableRendering(
    "queryChannelList",
    "/manager/channel"
);
const queryIssueList = new TableRendering("queryIssueList", "/manager/issue");
