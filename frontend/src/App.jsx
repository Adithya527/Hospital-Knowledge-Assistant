
import { useState } from "react";
import "./App.css";

const suggestedQuestions = [
  "What documents are required for patient admission?",
  "What is the hospital admission procedure?",
  "How are emergency patients handled?",
];

function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const askQuestion = async (selectedQuestion = question) => {
    const trimmedQuestion = selectedQuestion.trim();

    if (!trimmedQuestion || loading) return;

    setMessages((prev) => [
      ...prev,
      { role: "user", content: trimmedQuestion },
    ]);

    setQuestion("");
    setLoading(true);

    try {
     const response = await fetch("https://may-asin-anyone-concerns.trycloudflare.com/ask", {
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question: trimmedQuestion }),
      });

      if (!response.ok) {
        throw new Error("Unable to get a response from the server.");
      }

      const data = await response.json();

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer,
          sources: data.sources || [],
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content:
            "Unable to connect to the Hospital Knowledge Assistant. Please check whether the backend server is running.",
          sources: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const renderChatInput = () => (
    <div
      className={`chat-area ${
        messages.length === 0 ? "chat-area-home" : ""
      }`}
    >
      <textarea
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            askQuestion();
          }
        }}
        placeholder="Ask anything about hospital documents..."
        rows={3}
        aria-label="Ask a question about hospital documents"
      />

      <div className="chat-actions">
        <span>✧ Answers are based on hospital documents</span>

        <button
          onClick={() => askQuestion()}
          disabled={!question.trim() || loading}
        >
          {loading ? "Thinking..." : "Ask AI ↑"}
        </button>
      </div>
    </div>
  );

  return (
    <div className="app-container">

      {/* Sidebar */}
      <aside className="sidebar">
        <button
          className="new-chat"
          onClick={() => {
            setMessages([]);
            setQuestion("");
          }}
        >
          + New conversation
        </button>

        <p className="sidebar-label">YOUR ASSISTANT</p>

        <div className="sidebar-item active">
          ✧ Knowledge Assistant
        </div>

        <div className="sidebar-item">
          ▤ Hospital Documents
        </div>

        <div className="sidebar-footer">
          <div className="status">
            <span className="status-dot"></span>
            Local AI system
          </div>
          <p>Powered by Ollama</p>
        </div>
      </aside>

      {/* Main Content */}
      <main className="main-content">

        {messages.length === 0 ? (
          <>
            {/* Welcome Section */}
            <section className="welcome-section">
              <div className="welcome-icon">✚</div>

              <p className="eyebrow">
                SUREONE HOSPITAL AI ASSISTANT
              </p>

              <h1>Knowledge at your fingertips.</h1>

              <p className="description">
                Ask questions about hospital policies, admissions,
                procedures and operations. Get answers grounded in
                your hospital documents.
              </p>
            </section>

            {/* Chat Input - Appears Before Suggestions */}
            {renderChatInput()}

            {/* Suggested Questions */}
            <section className="suggestions-section">
              <p className="suggestions-heading">
                NOT SURE WHERE TO START? TRY ASKING
              </p>

              <div className="suggestions">
                {suggestedQuestions.map((item, index) => (
                  <button
                    key={index}
                    className="suggestion-card"
                    onClick={() => askQuestion(item)}
                  >
                    <span className="suggestion-icon">✧</span>

                    <span className="suggestion-text">
                      {item}
                    </span>

                    <span className="arrow">↗</span>
                  </button>
                ))}
              </div>
            </section>
          </>
        ) : (
          <>
            {/* Conversation */}
            <section className="conversation">
              {messages.map((message, index) => (
                <div
                  key={index}
                  className={`message ${message.role}`}
                >
                  <div className="message-role">
                    {message.role === "user"
                      ? "You"
                      : "Knowledge Assistant"}
                  </div>

                  <p>{message.content}</p>

                  {message.sources?.length > 0 && (
                    <div className="sources">
                      <strong>Sources</strong>

                      {message.sources.map((source, sourceIndex) => (
                        <div
                          key={sourceIndex}
                          className="source-item"
                        >
                          📄 {source.source} — Page {source.page}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))}

              {loading && (
                <div className="loading-message">
                  Searching hospital documents and generating an answer...
                </div>
              )}
            </section>

            {/* Chat Input During Conversation */}
            {renderChatInput()}
          </>
        )}

        <p className="disclaimer">
          AI-generated responses should be verified against official
          hospital policies.
        </p>

      </main>
    </div>
  );
}

export default App;
