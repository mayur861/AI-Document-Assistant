
import { useState, useEffect } from "react";
import {
  askQuestion,
  uploadDocument,
  getDocuments,
  deleteDocument,
} from "./services/api";
import "./App.css";

function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadMessage, setUploadMessage] = useState("");
  const [error, setError] = useState("");

  const [documents, setDocuments] = useState([]);
  const [documentsLoading, setDocumentsLoading] = useState(false);
  const [documentsError, setDocumentsError] = useState("");
  const [deletingFile, setDeletingFile] = useState("");

  // Fetch uploaded documents
  const loadDocuments = async () => {
    try {
      setDocumentsLoading(true);
      setDocumentsError("");

      const data = await getDocuments();
      setDocuments(data.documents || []);
    } catch (err) {
      setDocumentsError(err.message);
    } finally {
      setDocumentsLoading(false);
    }
  };

  // Load documents when page opens
  useEffect(() => {
    loadDocuments();
  }, []);

  const latestAnswer = [...messages]
    .reverse()
    .find((message) => message.type === "assistant");

  // Upload document
  const handleUpload = async () => {
    if (!file) {
      setUploadMessage("Please select a document first.");
      return;
    }

    setUploading(true);
    setUploadMessage("");
    setError("");

    try {
      const data = await uploadDocument(file);

      setUploadMessage(
        `Successfully uploaded ${data.filename}. ${data.stored_chunks} chunks stored.`
      );

      setFile(null);

      await loadDocuments();
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  };

  // Delete document
  const handleDelete = async (filename) => {
    const confirmed = window.confirm(
      `Are you sure you want to delete ${filename}?`
    );

    if (!confirmed) return;

    setDeletingFile(filename);
    setDocumentsError("");
    setUploadMessage("");

    try {
      const data = await deleteDocument(filename);

      setUploadMessage(data.message);

      await loadDocuments();
    } catch (err) {
      setDocumentsError(err.message);
    } finally {
      setDeletingFile("");
    }
  };

  // Ask AI
  const handleAsk = async () => {
    if (!question.trim() || loading) return;

    const currentQuestion = question.trim();
    setQuestion("");
    setError("");

    setMessages((previous) => [
      ...previous,
      { type: "user", text: currentQuestion },
    ]);

    setLoading(true);

    try {
      const data = await askQuestion(currentQuestion);

      setMessages((previous) => [
        ...previous,
        {
          type: "assistant",
          text: data.answer,
          sources: data.sources || [],
        },
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // Clear chat history
  const handleClearChat = () => {
    setMessages([]);
    setError("");
  };

  return (
    <div className="app">
      <header className="header">
        <h1>AI Document Assistant</h1>
        <p>
          Upload documents and get intelligent answers using AI.
        </p>
      </header>

      <main className="chat-container">

        {/* Document Upload */}
        <section className="upload-section">
          <h2>Upload Your Document</h2>

          <input
            type="file"
            accept=".pdf,.docx,.txt"
            onChange={(e) => setFile(e.target.files[0] || null)}
          />

          {file && <p>Selected: {file.name}</p>}

          <button
            onClick={handleUpload}
            disabled={uploading}
          >
            {uploading ? "Uploading..." : "Upload Document"}
          </button>

          {uploadMessage && (
            <p className="success">{uploadMessage}</p>
          )}
        </section>

        <hr />

        {/* Document Library */}
        <section className="documents-section">
          <h2>Document Library</h2>

          <button
            onClick={loadDocuments}
            disabled={documentsLoading || deletingFile !== ""}
          >
            {documentsLoading ? "Refreshing..." : "Refresh Documents"}
          </button>

          {documentsError && (
            <p className="error">{documentsError}</p>
          )}

          {documentsLoading ? (
            <p>Loading documents...</p>
          ) : documents.length === 0 ? (
            <p>No documents uploaded yet.</p>
          ) : (
            <div className="documents-list">
              {documents.map((document) => (
                <div
                  className="document-item"
                  key={document.filename}
                >
                  <div>
                    <strong>{document.filename}</strong>
                    <p>{document.total_chunks} chunks</p>
                  </div>

                  <button
                    className="delete-button"
                    onClick={() => handleDelete(document.filename)}
                    disabled={deletingFile !== ""}
                  >
                    {deletingFile === document.filename
                      ? "Deleting..."
                      : "Delete"}
                  </button>
                </div>
              ))}
            </div>
          )}
        </section>

        <hr />

        {/* Question Input */}
        <section className="question-section">
          <h2>Ask Your Document</h2>

          <textarea
            placeholder="Example: What is my CGPA?"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                handleAsk();
              }
            }}
          />

          <button onClick={handleAsk} disabled={loading}>
            {loading ? "Generating Answer..." : "Ask AI"}
          </button>

          {error && <p className="error">{error}</p>}
        </section>

        {/* Latest AI Answer */}
        <section className="latest-answer">
          <h2>AI Generated Answer</h2>

          {loading ? (
            <p>AI is thinking...</p>
          ) : latestAnswer ? (
            <>
              <p>{latestAnswer.text}</p>

              <h4>Sources</h4>

              {latestAnswer.sources?.map((source, index) => (
                <p key={index}>
                  {source.filename} — Chunk {source.chunk_index}
                </p>
              ))}
            </>
          ) : (
            <p>
              Your answer will appear here after asking a question.
            </p>
          )}
        </section>

        {/* Chat History */}
        <section className="history-section">
          <div className="history-header">
            <h2>Chat History</h2>

            <button
              className="clear-button"
              onClick={handleClearChat}
              disabled={messages.length === 0}
            >
              Clear History
            </button>
          </div>

          <div className="chat-history">
            {messages.length === 0 ? (
              <p className="empty-chat">
                Your conversation will appear here.
              </p>
            ) : (
              messages.map((message, index) => (
                <div
                  className={`message ${message.type}`}
                  key={index}
                >
                  <strong>
                    {message.type === "user" ? "You" : "AI Assistant"}
                  </strong>

                  <p>{message.text}</p>
                </div>
              ))
            )}
          </div>
        </section>

      </main>
    </div>
  );
}

export default App;
