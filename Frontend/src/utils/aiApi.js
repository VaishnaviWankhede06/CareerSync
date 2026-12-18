
import axios from "axios";

const AI_SERVICE_URL = import.meta.env.VITE_AI_SERVICE_URL;

export const analyzeResumeAPI = async (file) => {
    const formData = new FormData();
    formData.append("file", file);

    const response = await axios.post(
        `${AI_SERVICE_URL}/api/v1/resume/analyze`,
        formData
    );

    return response.data;
};

export const matchResumeWithJobAPI = async (file, jobDescription) => {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("job_description", jobDescription);

    const response = await axios.post(
        `${AI_SERVICE_URL}/api/v1/resume/match-job`,
        formData
    );

    return response.data;
};



const BACKEND_URL = import.meta.env.VITE_BACKEND_URL;

// Ask questions using uploaded documents (RAG)
export const askRAGQuestionAPI = async (
  question,
  top_k = 5,
  source = null,
  history = []
) => {
  const response = await axios.post(
    `${BACKEND_URL}/api/v1/ai/ask`,
    {
      question,
      top_k,
      source,
      history,
    },
    { withCredentials: true }
  );

  return response.data;
};



// Upload PDF/TXT document through Node.js backend
export const uploadRAGDocumentAPI = async (file) => {
    const formData = new FormData();
    formData.append("file", file);

    const response = await axios.post(
        `${BACKEND_URL}/api/v1/ai/upload`,
        formData,
        {
            withCredentials: true
        }
    );

    return response.data;
};

export const getRAGDocumentsAPI = async () => {
    const response = await axios.get(
        `${BACKEND_URL}/api/v1/ai/documents`,
        {
            withCredentials: true,
        }
    );

    return response.data;
};