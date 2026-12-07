import axios from "axios";

const TOKEN_KEY = "admin_access_token";

const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
    timeout: 180000,
    headers: {
        "Content-Type": "application/json",
    },
});


// ==================================================
// TOKEN MANAGEMENT
// ==================================================

export const getToken = () => {
    return sessionStorage.getItem(TOKEN_KEY);
};

export const setToken = (token) => {
    sessionStorage.setItem(TOKEN_KEY, token);
};

export const logout = () => {
    sessionStorage.removeItem(TOKEN_KEY);
};

export const isAuthenticated = () => {
    return Boolean(getToken());
};


// ==================================================
// REQUEST INTERCEPTOR
// ==================================================

api.interceptors.request.use(
    (config) => {

        const token = getToken();

        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }

        return config;
    },

    (error) => Promise.reject(error)
);


// ==================================================
// RESPONSE INTERCEPTOR
// ==================================================

api.interceptors.response.use(
    (response) => response,

    (error) => {

        if (
            error.response?.status === 401 &&
            error.config?.url !== "/auth/admin/login" &&
            getToken()
        ) {
            logout();

            window.dispatchEvent(
                new Event("auth:expired")
            );
        }

        return Promise.reject(error);
    }
);


// ==================================================
// ADMIN LOGIN
// ==================================================

export const loginAdmin = async (email, password) => {

    const response = await api.post(
        "/auth/admin/login",
        {
            email,
            password
        }
    );

    setToken(response.data.access_token);

    return response.data;
};


// ==================================================
// CURRENT ADMIN PROFILE
// ==================================================

export const getCurrentAdmin = async () => {

    const response = await api.get("/auth/admin/me");

    return response.data;
};


// ==================================================
// PENDING APPROVALS
// ==================================================

export const getPendingApprovals = async () => {

    const response = await api.get("/approvals/pending");

    return response.data;
};


// ==================================================
// APPROVE OR REJECT REFUND
// ==================================================

export const reviewApproval = async (
    approvalId,
    decision
) => {

    const response = await api.post(
        `/approvals/${approvalId}/review`,
        {
            decision
        }
    );

    return response.data;
};


// ==================================================
// APPROVAL HISTORY
// ==================================================

export const getApprovalHistory = async (
    status = "all",
    limit = 10,
    offset = 0
) => {

    const response = await api.get(
        "/approvals/history",
        {
            params: {
                status,
                limit,
                offset
            }
        }
    );

    return response.data;
};


// ==================================================
// REFUND RECOVERY
// ==================================================

export const runRecovery = async () => {

    const response = await api.post("/recovery/run");

    return response.data;
};


// ==================================================
// BACKEND HEALTH
// ==================================================

export const checkHealth = async () => {

    const response = await api.get("/health");

    return response.data;
};


export default api;