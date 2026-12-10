
import axios from "axios";

const AI_SERVICE_URL = import.meta.env.VITE_AI_SERVICE_URL;
const BACKEND_URL = import.meta.env.VITE_BACKEND_URL;

// Generate roadmap using FastAPI + Gemini
export const generateRoadmapAPI = async (roadmapData) => {
    const response = await axios.post(
        `${AI_SERVICE_URL}/api/v1/roadmap/generate`,
        roadmapData
    );
    return response.data;
};

// Save generated roadmap in MongoDB
export const saveRoadmapAPI = async (roadmapData) => {
    const response = await axios.post(
        `${BACKEND_URL}/api/v1/roadmaps/save`,
        roadmapData,
        { withCredentials: true }
    );
    return response.data;
};

// Fetch logged-in user's roadmaps
export const getMyRoadmapsAPI = async () => {
    const response = await axios.get(
        `${BACKEND_URL}/api/v1/roadmaps/my`,
        { withCredentials: true }
    );
    return response.data;
};

// Update weekly progress
export const updateRoadmapProgressAPI = async (progressData) => {
    const response = await axios.patch(
        `${BACKEND_URL}/api/v1/roadmaps/progress`,
        progressData,
        { withCredentials: true }
    );
    return response.data;
};
