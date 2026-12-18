import  { useState, useRef, useEffect } from "react";
import {
  askRAGQuestionAPI,
  uploadRAGDocumentAPI,
  getRAGDocumentsAPI,
} from "@/utils/aiApi";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { toast } from "sonner";
import { Button } from "@radix-ui/themes";
import {
  Send,
  Bot,
  User,
  FileText,
  Loader2,
  Upload,
  Trash2,
} from "lucide-react";

const AIDocumentChat = () => {
  const [question, setQuestion] = useState("");
  const [chat, setChat] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
const [uploading, setUploading] = useState(false);
const [documents, setDocuments] = useState([]);
const [selectedDocument, setSelectedDocument] = useState("all");
const [documentsLoading, setDocumentsLoading] = useState(false);
const fileInputRef = useRef(null);


const fetchDocuments = async () => {
  setDocumentsLoading(true);

  try {
    const response = await getRAGDocumentsAPI();

    setDocuments(response.documents || []);
  } catch (error) {
    console.error("Fetch Documents Error:", error);
    toast.error("Unable to fetch uploaded documents.");
  } finally {
    setDocumentsLoading(false);
  }
};

useEffect(() => {
  fetchDocuments();
}, []);


const handleFileChange = (e) => {
  const file = e.target.files?.[0];

  if (!file) return;

  const extension = file.name.split(".").pop().toLowerCase();

  if (!["pdf", "txt"].includes(extension)) {
    toast.error("Only PDF and TXT files are allowed.");
    e.target.value = "";
    return;
  }

  if (file.size > 5 * 1024 * 1024) {
    toast.error("File size must not exceed 5 MB.");
    e.target.value = "";
    return;
  }

  setSelectedFile(file);
};

const handleUpload = async () => {
  if (uploading || loading) {
    toast.error("Please wait for the current operation to finish.");
    return;
  }

  if (!selectedFile) {
    toast.error("Please select a document.");
    return;
  }

  setUploading(true);

  try {
    const response = await uploadRAGDocumentAPI(selectedFile);

    toast.success(response.message || "Document uploaded successfully.");

    setSelectedFile(null);

    await fetchDocuments();

    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  } catch (error) {
    toast.error(
      error.response?.data?.message ||
      error.response?.data?.detail ||
      "Document upload failed."
    );
  } finally {
    setUploading(false);
  }
};

const handleClearChat = () => {
  if (loading) return;

  setChat([]);
  setQuestion("");
  toast.success("Chat cleared successfully.");
};

  const submitQuestion = async (e) => {
    e.preventDefault();
     
    if (loading || uploading) {
  toast.error("Please wait for the current operation to finish.");
  return;
}

    if (!question.trim()) {
      toast.error("Please enter a question.");
      return;
    }

    const currentQuestion = question.trim();

    setChat((prev) => [
      ...prev,
      { role: "user", content: currentQuestion },
    ]);

    setQuestion("");
    setLoading(true);

    try {
const conversationHistory = chat.slice(-10).map((message) => ({
  role: message.role,
  content: message.content,
}));

const response = await askRAGQuestionAPI(
  currentQuestion,
  5,
  selectedDocument === "all" ? null : selectedDocument,
  conversationHistory
);

      if (!response.success) {
        throw new Error(response.message || "Unable to get an answer.");
      }

      setChat((prev) => [
        ...prev,
        {
          role: "assistant",
          content: response.answer,
          sources: response.sources || [],
        },
      ]);
    } catch (error) {
      console.error("AI Chat Error:", error);

      toast.error(
        error.response?.data?.message ||
        error.message ||
        "Something went wrong."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 p-4 md:p-8">
      <div className="max-w-4xl mx-auto">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">
            AI Document Chat
          </h1>
          <p className="text-gray-600 mt-2">
            Ask questions and get answers from your indexed documents.
          </p>
        </div>


{/* Document Upload Section */}
<div className="bg-white border rounded-xl p-5 mb-6 shadow-sm">
  <div className="flex items-center gap-2 mb-3">
    <FileText className="text-purple-600 w-6 h-6" />
    <h2 className="text-lg font-semibold">
      Upload Your Document
    </h2>
  </div>

  <p className="text-sm text-gray-500 mb-4">
    Upload PDF or TXT files (Maximum size: 5 MB).
  </p>

<div className="mb-4">
  <label className="block text-sm font-medium text-gray-700 mb-2">
    Search in documents
  </label>

  <select
    value={selectedDocument}
    onChange={(e) => setSelectedDocument(e.target.value)}
    disabled={documentsLoading}
    className="w-full border rounded-lg px-3 py-2 outline-none focus:ring-2 focus:ring-purple-500"
  >
    <option value="all">All Documents</option>

    {documents.map((document) => (
      <option key={document.filename} value={document.filename}>
        {document.filename}
      </option>
    ))}
  </select>

  <p className="text-xs text-gray-500 mt-1">
    {documentsLoading
      ? "Loading documents..."
      : `${documents.length} document(s) available`}
  </p>
</div>

  <input
    type="file"
    accept=".pdf,.txt"
    ref={fileInputRef}
    onChange={handleFileChange}
    className="hidden"
  />

  <div className="flex flex-wrap items-center gap-3">
    <Button
      type="button"
      variant="outline"
      onClick={() => fileInputRef.current?.click()}
      disabled={uploading}
    >
      <Upload className="w-4 h-4 mr-2" />
      Choose File
    </Button>

    {selectedFile && (
      <span className="text-sm text-gray-600 break-all">
        {selectedFile.name}
      </span>
    )}

    <Button
      type="button"
      onClick={handleUpload}
      disabled={!selectedFile || uploading}
      className="bg-purple-600 hover:bg-purple-700"
    >
      {uploading ? "Uploading..." : "Upload & Index"}
    </Button>
  </div>
</div>

 
        <div className="bg-white rounded-xl shadow-sm border h-[65vh] flex flex-col">
          <div className="flex justify-end border-b p-3">
  <Button
    type="button"
    variant="outline"
    color="red"
    onClick={handleClearChat}
    disabled={chat.length === 0 || loading}
  >
    <Trash2 className="w-4 h-4 mr-2" />
    Clear Chat
  </Button>
</div>
          <div className="flex-1 overflow-y-auto p-4 space-y-5">
            {chat.length === 0 && (
              <div className="h-full flex flex-col items-center justify-center text-center">
                <Bot className="w-14 h-14 text-purple-600 mb-3" />
                <h2 className="text-xl font-semibold">
                  How can I help you?
                </h2>
                <p className="text-gray-500 mt-2">
                  Ask anything about your uploaded documents.
                </p>
              </div>
            )}

            {chat.map((message, index) => (
              <div
                key={index}
                className={`flex gap-3 ${
                  message.role === "user"
                    ? "justify-end"
                    : "justify-start"
                }`}
              >
                {message.role === "assistant" && (
                  <div className="bg-purple-100 rounded-full p-2 h-fit">
                    <Bot className="w-5 h-5 text-purple-700" />
                  </div>
                )}

                <div
                  className={`max-w-[85%] rounded-xl p-4 ${
                    message.role === "user"
                      ? "bg-purple-600 text-white"
                      : "bg-gray-100 text-gray-800"
                  }`}
                >
                  {message.role === "assistant" ? (
  <div className="text-sm leading-7 break-words space-y-2">
    <ReactMarkdown
      remarkPlugins={[remarkGfm]}
      components={{
        h1: ({ children }) => (
          <h1 className="text-xl font-bold mt-3 mb-2">{children}</h1>
        ),
        h2: ({ children }) => (
          <h2 className="text-lg font-bold mt-3 mb-2">{children}</h2>
        ),
        h3: ({ children }) => (
          <h3 className="text-base font-bold mt-2 mb-1">{children}</h3>
        ),
        p: ({ children }) => <p className="mb-2">{children}</p>,
        ul: ({ children }) => (
          <ul className="list-disc pl-6 mb-2 space-y-1">{children}</ul>
        ),
        ol: ({ children }) => (
          <ol className="list-decimal pl-6 mb-2 space-y-1">{children}</ol>
        ),
        strong: ({ children }) => (
          <strong className="font-bold">{children}</strong>
        ),
        code: ({ children }) => (
          <code className="bg-gray-200 px-1 py-0.5 rounded text-sm">
            {children}
          </code>
        ),
      }}
    >
      {message.content}
    </ReactMarkdown>
  </div>
) : (
  <p className="whitespace-pre-wrap">{message.content}</p>
)}

                  {message.sources?.length > 0 && (
                    <div className="mt-4 border-t border-gray-300 pt-3">
                      <p className="text-sm font-semibold mb-2">
                        Sources:
                      </p>

                      {message.sources.map((source, i) => (
                        <div
                          key={i}
                          className="flex items-center gap-2 text-sm mb-1"
                        >
                          <FileText className="w-4 h-4" />
                          <span>{source}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                {message.role === "user" && (
                  <div className="bg-purple-100 rounded-full p-2 h-fit">
                    <User className="w-5 h-5 text-purple-700" />
                  </div>
                )}
              </div>
            ))}

            {loading && (
              <div className="flex items-center gap-2 text-gray-500">
                <Loader2 className="w-5 h-5 animate-spin" />
                AI is searching your documents...
              </div>
            )}
          </div>

          <form
            onSubmit={submitQuestion}
            className="border-t p-4 flex gap-3"
          >
            <input
              type="text"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask a question about your documents..."
              disabled={loading}
              className="flex-1 border rounded-lg px-4 py-3 outline-none focus:ring-2 focus:ring-purple-500"
            />

            <Button
              type="submit"
              disabled={loading || !question.trim()}
              className="bg-purple-600 hover:bg-purple-700"
            >
              <Send className="w-4 h-4 mr-2" />
              Ask
            </Button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default AIDocumentChat;
