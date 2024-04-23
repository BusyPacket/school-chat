function fetchNoteList() {
    fetch("/note/list_note")
        .then((response) => response.json())
        .then((data) => {
            const noteList = document.getElementById("note_list");
            noteList.innerHTML = "";
            for (let noteBook of data["msg"]) {
                const li = document.createElement("li");
                const a = document.createElement("a");
                a.textContent = noteBook[0];
                li.appendChild(a);
                noteList.appendChild(li);
            }
        })
        .catch((error) => {
            console.log(error);
        });
}

const addNoteButton = document.getElementById("add_note");
addNoteButton.addEventListener("click", function () {
    const newNoteName = prompt("为这个笔记本取个名字吧：");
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
        });
});

// 初始化
window.onload = function () {
    fetchNoteList();
};
