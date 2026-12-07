import axios from "axios";

const TOKEN_KEY = "customer_access_token";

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
            error.config?.url !== "/auth/customer/login" &&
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
// CUSTOMER LOGIN
// ==================================================

export const loginCustomer = async (email, password) => {

    const response = await api.post(
        "/auth/customer/login",
        {
            email,
            password
        }
    );

    setToken(response.data.access_token);

    return response.data;
};


// ==================================================
// CURRENT CUSTOMER PROFILE
// ==================================================

export const getCurrentCustomer = async () => {

    const response = await api.get("/auth/customer/me");

    return response.data;
};


// ==================================================
// CUSTOMER ORDERS
// ==================================================

export const getCustomerOrders = async () => {

    const response = await api.get("/customers/me/orders");

    return response.data;
};


// ==================================================
// ORDER DETAILS
// ==================================================

export const getOrder = async (orderId) => {

    const response = await api.get(`/orders/${orderId}`);

    return response.data;
};


// ==================================================
// TICKET DETAILS
// ==================================================

export const getTicket = async (ticketId) => {

    const response = await api.get(`/tickets/${ticketId}`);

    return response.data;
};


// ==================================================
// CUSTOMER CHAT
// ==================================================

export const sendMessage = async (
    customerMessage,
    orderId = null,
    conversationId = null
) => {

    const response = await api.post("/chat", {

        customer_message: customerMessage,

        order_id: orderId ? Number(orderId) : null,

        conversation_id: conversationId

    });

    return response.data;
};


// ==================================================
// CHAT STATUS
// ==================================================

export const getChatStatus = async (threadId) => {

    const response = await api.get(
        `/chat/${threadId}/status`
    );

    return response.data;
};


// ==================================================
// CREATE CONVERSATION
// ==================================================

export const createConversation = async () => {

    const response = await api.post("/chat/conversations");

    return response.data;
};


// ==================================================
// GET CUSTOMER CONVERSATIONS
// ==================================================

export const getConversations = async () => {

    const response = await api.get("/chat/conversations");

    return response.data;
};


// ==================================================
// GET CONVERSATION MESSAGES
// ==================================================

export const getConversationMessages = async (
    conversationId
) => {

    const response = await api.get(
        `/chat/conversations/${conversationId}/messages`
    );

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