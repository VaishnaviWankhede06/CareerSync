
import axios from "axios";

const AI_SERVICE_URL =
  process.env.AI_SERVICE_URL || "http://127.0.0.1:8000";



export const askRAGQuestion = async (
  question: string,
  top_k: number = 5,
  source?: string,
  userId?: string,
  history: { role: "user" | "assistant"; content: string }[] = []
) => {
  if (!userId) {
    throw new Error("User ID is required.");
  }

  const response = await axios.post(
    `${AI_SERVICE_URL}/api/v1/rag/ask`,
    {
      question,
      top_k,
      source: source || null,
      history,
    },
    {
      timeout: 60000,
      headers: {
        "X-User-ID": userId,
      },
    }
  );

  return response.data;
};




import FormData from "form-data";

// Forward uploaded document and authenticated user ID to FastAPI
export const uploadRAGDocument = async (
  file: Express.Multer.File,
  userId: string
) => {
  const formData = new FormData();

  formData.append("file", file.buffer, {
    filename: file.originalname,
    contentType: file.mimetype,
  });

  formData.append("user_id", userId);

  const response = await axios.post(
    `${AI_SERVICE_URL}/api/v1/rag/upload`,
    formData,
    {
      headers: formData.getHeaders(),
      timeout: 120000,
      maxBodyLength: 5 * 1024 * 1024 + 1024,
    }
  );

  return response.data;
};


export const getRAGDocuments = async (userId: string) => {
  if (!userId) {
    throw new Error("User ID is required.");
  }

  const response = await axios.get(
    `${AI_SERVICE_URL}/api/v1/rag/documents`,
    {
      timeout: 30000,
      headers: {
        "X-User-ID": userId,
      },
    }
  );

  return response.data;
};