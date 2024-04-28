let show_note_id = null;
let note_id_list = [];
function fetchNoteList() {
    fetch("/note/list_note")
        .then((response) => response.json())
        .then((data) => {
            const noteList = document.getElementById("note_list");
            noteList.innerHTML = "";
            note_id_list = [];
            for (let noteBook of data["msg"]) {
                const li = document.createElement("li");
                const button = document.createElement("button");
                button.textContent = noteBook[0];
                note_id_list.push(noteBook[1]);
                button.addEventListener("click", function () {
                    const note_name = document.getElementById("note_name_show");
                    note_name.textContent = noteBook[0];
                    getNoteData(noteBook[1]);
                    show_note_id = noteBook[1];
                });
                li.appendChild(button);
                noteList.appendChild(li);
            }
        })
        .catch((error) => {
            console.log(error);
        });
}
function getNoteData(noteId) {
    if (show_note_id !== null) {
        saveNote();
    }
    const noteData = document.getElementById("note_data");
    noteData.setAttribute("placeholder", "数据加载中");
    noteData.value = null;
    const formData = new FormData();
    formData.append("note_id", noteId);

    fetch("/note/query_note_data", {
        method: "POST",
        body: formData,
    })
        .then((response) => response.json())
        .then((data) => {
            noteData.setAttribute("placeholder", "来点赛博笔记");
            const lastSaveTime = document.getElementById("last_save_time");
            lastSaveTime.textContent = timestampToDate(data["msg"][0]);
            if (data["msg"][1]) {
                noteData.value = data["msg"][1];
            } else {
                noteData.value = null;
            }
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
        formData.append("note_id", show_note_id);
        fetch("/note/rm_note", {
            method: "POST",
            body: formData,
        })
            .then((response) => response.json())
            .then((data) => {
                if (data["msg"]) {
                    const noteData = document.getElementById("note_data");
                    noteData.textContent = "该笔记本已被删除！";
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
    const formData = new FormData();
    const noteData = document.getElementById("note_data");
    const result = note_id_list.indexOf(show_note_id);
    if (result === -1) {
        return false;
    }
    formData.append("note_id", show_note_id);
    formData.append("note_data", noteData.value);
    fetch("/note/save_note", {
        method: "POST",
        body: formData,
    })
        .then((response) => response.json())
        .then((data) => {
            if (data["msg"]) {
                const time = timestampToDate(new Date().getTime());
                const lastSaveTime = document.getElementById("last_save_time");
                lastSaveTime.textContent = time;
            } else {
                alert("该笔记本不存在，保存失败！");
            }
        })
        .catch((error) => {
            console.log(error);
            alert("笔记保存失败！");
        });
}

const renameNoteButton = document.getElementById("rename_note");
renameNoteButton.addEventListener("click", function () {
    const formData = new FormData();
    const newNoteName = prompt("为这个笔记本取个名字吧：");
    formData.append("note_id", show_note_id);
    formData.append("note_name", newNoteName);
    fetch("/note/rename_note", {
        method: "POST",
        body: formData,
    })
        .then((response) => response.json())
        .then((data) => {
            if (data["msg"]) {
                fetchNoteList();
                const note_name = document.getElementById("note_name_show");
                note_name.textContent = newNoteName;
            } else {
                alert("该笔记本不存在，重命名失败！");
            }
        })
        .catch((error) => {
            console.log(error);
            alert("笔记重命名失败！");
        });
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
    const noteData = document.getElementById("note_data");
    const noteName = document.getElementById("note_name_show");
    exportNoteAsFile(noteData.value, noteName.textContent);
});

// 初始化
window.onload = function () {
    fetchNoteList();
};
