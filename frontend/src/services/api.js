
const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export async function askQuestion(question) {
    const response = await fetch(`${API_URL}/api/documents/ask`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ question }),
    });

    if (!response.ok) {
        throw new Error("Failed to get answer from AI.");
    }

    return await response.json();
}

export async function uploadDocument(file) {
    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch(`${API_URL}/api/documents/upload`, {
        method: "POST",
        body: formData,
    });

    if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || "Document upload failed.");
    }

    return await response.json();
}

export async function getDocuments() {
    const response = await fetch(`${API_URL}/api/documents/list`);

    if (!response.ok) {
        throw new Error("Failed to fetch documents.");
    }

    return await response.json();
}

export async function deleteDocument(filename) {
    const response = await fetch(
        `${API_URL}/api/documents/delete/${encodeURIComponent(filename)}`,
        { method: "DELETE" }
    );

    if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || "Failed to delete document.");
    }

    return await response.json();
}
