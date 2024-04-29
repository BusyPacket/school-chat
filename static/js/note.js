let note_id_list = [];
const openNote = {
    id: null,
    name: null,
    updateTime: null,
    content: null,
};

function refreshShowNoteInfo(noteId, noteName) {
    openNote.id = noteId;
    openNote.name = noteName;
    const noteNameE = document.getElementById("note_name_show");
    noteNameE.textContent = "-" + openNote.name;
}

function loadNoteList(data) {
    const noteList = document.getElementById("note_list");
    noteList.innerHTML = "";
    note_id_list = [];
    for (let noteBook of data["msg"]) {
        const noteId = noteBook[1];
        const noteName = noteBook[0];
        const li = document.createElement("li");
        const button = document.createElement("button");
        button.textContent = noteName;
        note_id_list.push(noteId);
        button.addEventListener("click", function () {
            getNoteData(noteId, noteName);
        });
        li.appendChild(button);
        noteList.appendChild(li);
    }
}

function fetchNoteList() {
    fetch("/note/list_note")
        .then((response) => response.json())
        .then((data) => {
            loadNoteList(data);
        })
        .catch((error) => {
            console.log(error);
        });
}

function getNoteData(noteId, noteName) {
    if (openNote.id !== null) {
        saveNote();
    }
    refreshShowNoteInfo(noteId, noteName);
    const textArea = document.getElementById("note_data");
    textArea.setAttribute("placeholder", "数据加载中");
    textArea.value = null;
    const formData = new FormData();
    formData.append("note_id", noteId);

    fetch("/note/query_note_data", {
        method: "POST",
        body: formData,
    })
        .then((response) => response.json())
        .then((data) => {
            textArea.setAttribute("placeholder", "来点赛博笔记");
            textArea.removeAttribute("readonly");
            openNote.updateTime = timestampToDate(data["msg"][0]);
            document.getElementById("last_save_time").textContent =
                openNote.updateTime;
            textArea.value = data["msg"][1];
        });
}

const addNoteButton = document.getElementById("add_note");
addNoteButton.addEventListener("click", function () {
    const newNoteName = prompt("为这个笔记本取个名字吧：");
    if (newNoteName) {
        const formData = new FormData();
        formData.append("note_name", newNoteName);
        fetch("/note/add_note", {
            method: "POST",
            body: formData,
        })
            .then((response) => response.json())
            .then((data) => {
                if (data["msg"]) {
                    fetchNoteList();
                }
            })
            .catch((error) => {
                console.log(error);
                alert("笔记本创建失败");
            });
    }
});

const rmNoteButton = document.getElementById("rm_note");
rmNoteButton.addEventListener("click", function () {
    const userChoice = window.confirm(
        "这个是一个不可恢复的操作，你的笔记将被永久删除！"
    );
    if (userChoice) {
        const formData = new FormData();
        formData.append("note_id", openNote.id);
        fetch("/note/rm_note", {
            method: "POST",
            body: formData,
        })
            .then((response) => response.json())
            .then((data) => {
                if (data["msg"]) {
                    const textArea = document.getElementById("note_data");
                    textArea.value = null;
                    textArea.setAttribute("placeholder", "请打开一个笔记本");
                    textArea.setAttribute("readonly", "readonly");
                    document.getElementById("note_name_show").textContent =
                        "-已被删除";
                    fetchNoteList();
                } else {
                    alert("该笔记本已被删除！");
                }
            })
            .catch((error) => {
                console.log(error);
                alert("该笔记本不存在，无法删除，请刷新页面");
            });
    }
});

const saveNoteButton = document.getElementById("save_note");
saveNoteButton.addEventListener("click", function () {
    saveNote();
});

function saveNote() {
    if (note_id_list.includes(openNote.id)) {
        const formData = new FormData();
        const noteData = document.getElementById("note_data");
        formData.append("note_id", openNote.id);
        formData.append("note_data", noteData.value);
        fetch("/note/save_note", {
            method: "POST",
            body: formData,
        })
            .then((response) => response.json())
            .then((data) => {
                if (data["msg"]) {
                    openNote.updateTime = timestampToDate(new Date().getTime());
                    document.getElementById("last_save_time").textContent =
                        openNote.updateTime;
                } else {
                    alert("该笔记本不存在，保存失败！");
                }
            })
            .catch((error) => {
                console.log(error);
                alert("笔记保存失败！");
            });
    }
}

const renameNoteButton = document.getElementById("rename_note");
renameNoteButton.addEventListener("click", function () {
    if (note_id_list.includes(openNote.id)) {
        const newNoteName = prompt("为这个笔记本取个新名字吧：");
        if (newNoteName) {
            const formData = new FormData();
            formData.append("note_id", openNote.id);
            formData.append("note_name", newNoteName);
            fetch("/note/rename_note", {
                method: "POST",
                body: formData,
            })
                .then((response) => response.json())
                .then((data) => {
                    if (data["msg"]) {
                        fetchNoteList();
                        refreshShowNoteInfo(openNote.id, newNoteName);
                    } else {
                        alert("该笔记本不存在，重命名失败！");
                    }
                })
                .catch((error) => {
                    console.log(error);
                    alert("笔记重命名失败！");
                });
        }
    }
});

function exportNoteAsFile(str, filename) {
    const blob = new Blob([str], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const downloadLink = document.createElement("a");
    downloadLink.href = url;
    downloadLink.download = filename;
    document.body.appendChild(downloadLink);
    downloadLink.click();
    document.body.removeChild(downloadLink);
}

const exportNoteButton = document.getElementById("export_note");
exportNoteButton.addEventListener("click", function () {
    if (note_id_list.includes(openNote.id)) {
        exportNoteAsFile(
            document.getElementById("note_data").value,
            openNote.name
        );
    }
});

// 初始化
window.onload = function () {
    fetchNoteList();
};
