// export const USER_API_END_POINT="http://localhost:8000/api/v1/user";
// export const JOB_API_END_POINT="http://localhost:8000/api/v1/job";
// export const APPLICATION_API_END_POINT="http://localhost:8000/api/v1/application";
// export const COMPANY_API_END_POINT="http://localhost:8000/api/v1/company";

// export const BACKEND_URL = "http://localhost:8000";

// export const BACKEND_URL = "https://careersync-backend-9eo6.onrender.com";

export const BACKEND_URL =
  import.meta.env.VITE_BACKEND_URL ||
  "https://careersync-backend-9eo6.onrender.com";
export const USER_API_END_POINT = `${BACKEND_URL}/api/v1/user`;
export const JOB_API_END_POINT = `${BACKEND_URL}/api/v1/job`;
export const APPLICATION_API_END_POINT = `${BACKEND_URL}/api/v1/application`;
export const COMPANY_API_END_POINT = `${BACKEND_URL}/api/v1/company`;
export const NOTIFICATION_API_END_POINT = `${BACKEND_URL}/api/v1/notifications`;