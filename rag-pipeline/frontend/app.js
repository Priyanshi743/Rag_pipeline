const BASE_URL = "http://localhost:8080/api";

// ------------------------
// Upload multiple files
// ------------------------
async function uploadFiles() {
    const fileInput = document.getElementById("fileInput");
    if (!fileInput.files.length) {
        alert("Please select at least one file to upload.");
        return;
    }
    if (fileInput.files.length > 20) {
        alert("You can upload a maximum of 20 files at once.");
        return;
    }

    const formData = new FormData();
    for (let i = 0; i < fileInput.files.length; i++) {
        formData.append("files", fileInput.files[i]);
    }

    try {
        const response = await fetch(`${BASE_URL}/upload`, {
            method: "POST",
            body: formData
        });
        const data = await response.json();
        let message = data.message;
        if (data.files) {
            data.files.forEach(file => {
                message += `\n${file.filename} - Pages: ${file.pages}, Chunks: ${file.chunks}`;
            });
        }
        document.getElementById("uploadStatus").innerText = message;
    } catch (error) {
        console.error(error);
        alert("Error uploading files. See console for details.");
    }
}

// ------------------------
// Ask a question
// ------------------------
async function askQuestion() {
    const question = document.getElementById("questionInput").value;
    if (!question) return alert("Please enter a question.");

    const formData = new FormData();
    formData.append("question", question);

    try {
        const response = await fetch(`${BASE_URL}/query`, {
            method: "POST",
            body: formData
        });
        const data = await response.json();
        const box = document.getElementById("answerBox");
        box.innerHTML = `<strong>Answer:</strong> ${data.answer}<br><strong>Context:</strong> ${data.context}`;
    } catch (error) {
        console.error(error);
        alert("Error fetching answer. See console for details.");
    }
}

// ------------------------
// Fetch metadata
// ------------------------
async function fetchMetadata() {
    try {
        const response = await fetch(`${BASE_URL}/metadata`);
        const data = await response.json();
        const list = document.getElementById("metadataList");
        list.innerHTML = "";

        data.forEach(doc => {
            const li = document.createElement("li");
            li.textContent = `${doc.filename} - Pages: ${doc.pages || 'N/A'}, Chunks: ${doc.chunks}`;
            list.appendChild(li);
        });
    } catch (error) {
        console.error(error);
        alert("Error fetching metadata. See console for details.");
    }
}
