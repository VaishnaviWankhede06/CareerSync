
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
