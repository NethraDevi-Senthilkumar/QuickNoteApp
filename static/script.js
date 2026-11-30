async function saveNote() {
    const note = document.getElementById("note").value;

    if (note.trim() === "") {
        alert("Please write a note first!");
        return;
    }

    const response = await fetch("/api/notes", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ content: note })
    });

    const result = await response.json();

    if (!response.ok) {
        alert(result.error);
        return;
    }

    alert(result.message);

    document.getElementById("note").value = "";

    loadNotes();
}


async function loadNotes() {
    const response = await fetch("/api/notes");

    if (!response.ok) {
        alert("Please login first!");
        window.location.href = "/login";
        return;
    }

    const notes = await response.json();

    const container = document.getElementById("notes");

    container.innerHTML = "";

    notes.forEach(note => {
        const div = document.createElement("div");

        const p = document.createElement("p");
        p.textContent = note[1];

        const editButton = document.createElement("button");
        editButton.textContent = "Edit";
        editButton.onclick = () => editNote(note[0], note[1]);

        const deleteButton = document.createElement("button");
        deleteButton.textContent = "Delete";
        deleteButton.onclick = () => deleteNote(note[0]);

        div.appendChild(p);
        div.appendChild(editButton);
        div.appendChild(deleteButton);

        container.appendChild(div);
    });
}


async function editNote(id, oldContent) {
    const newContent = prompt("Edit your note:", oldContent);

    if (newContent === null || newContent.trim() === "") {
        return;
    }

    const response = await fetch(`/api/notes/${id}`, {
        method: "PUT",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ content: newContent })
    });

    const result = await response.json();

    alert(result.message || result.error);

    loadNotes();
}


async function deleteNote(id) {
    const confirmDelete = confirm("Are you sure you want to delete this note?");

    if (!confirmDelete) {
        return;
    }

    const response = await fetch(`/api/notes/${id}`, {
        method: "DELETE"
    });

    const result = await response.json();

    alert(result.message || result.error);

    loadNotes();
}


loadNotes();