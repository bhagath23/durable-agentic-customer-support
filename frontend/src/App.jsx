import { useState, useEffect } from "react";

import {
    Bot,
    MessageSquare,
    Package,
    Activity,
    Database,
    Workflow,
    LogOut,
    UserCircle,
    LoaderCircle,
    AlertCircle
} from "lucide-react";

import Login from "./pages/Login";
import MyOrders from "./pages/MyOrders";
import CustomerChat from "./components/CustomerChat";

import {
    checkHealth,
    getCurrentCustomer,
    getToken,
    logout
} from "./services/api";

import "./App.css";


export default function App() {

    const [customer, setCustomer] = useState(null);

    const [initializing, setInitializing] = useState(true);

    const [sessionError, setSessionError] = useState("");

    const [sessionAttempt, setSessionAttempt] = useState(0);

    const [activePage, setActivePage] = useState("orders");

    const [selectedOrder, setSelectedOrder] = useState(null);

    const [online, setOnline] = useState(null);

    const [chatSessions, setChatSessions] = useState([]);


    // ========================================================
    // HANDLE LOGOUT
    // ========================================================

    const handleLogout = () => {

        logout();

        setCustomer(null);

        setSelectedOrder(null);

        setChatSessions([]);

        setActivePage("orders");

        setSessionError("");

        setInitializing(false);

    };


    // ========================================================
    // HANDLE EXPIRED JWT
    // ========================================================

    useEffect(() => {

        const handleSessionExpired = () => {

            logout();

            setCustomer(null);

            setSelectedOrder(null);

            setChatSessions([]);

            setActivePage("orders");

            setSessionError("");

            setInitializing(false);

        };

        window.addEventListener(
            "auth:expired",
            handleSessionExpired
        );

        return () => {

            window.removeEventListener(
                "auth:expired",
                handleSessionExpired
            );

        };

    }, []);


    // ========================================================
    // RESTORE CUSTOMER LOGIN AFTER REFRESH
    // ========================================================

    useEffect(() => {

        let active = true;

        const initializeSession = async () => {

            setInitializing(true);
            setSessionError("");

            const token = getToken();

            if (!token) {

                if (active) {
                    setInitializing(false);
                }

                return;

            }

            try {

                const result = await getCurrentCustomer();

                if (active && getToken() === token) {

                    setCustomer(result);

                }

            } catch (error) {

                if (!active) return;

                const status = error.response?.status;

                if (status === 401 || status === 403) {

                    logout();

                    setCustomer(null);

                } else {

                    setSessionError(
                        "Unable to verify your session. " +
                        "Please check the backend connection."
                    );

                }

            } finally {

                if (active) {

                    setInitializing(false);

                }

            }

        };

        initializeSession();

        return () => {

            active = false;

        };

    }, [sessionAttempt]);


    // ========================================================
    // BACKEND HEALTH MONITORING
    // ========================================================

    useEffect(() => {

        let active = true;

        const checkConnection = async () => {

            try {

                await checkHealth();

                if (active) setOnline(true);

            } catch {

                if (active) setOnline(false);

            }

        };

        checkConnection();

        const interval = setInterval(
            checkConnection,
            30000
        );

        return () => {

            active = false;

            clearInterval(interval);

        };

    }, []);


    // ========================================================
    // SUCCESSFUL CUSTOMER LOGIN
    // ========================================================

    const handleLogin = (customerData) => {

        setCustomer(customerData);

        setSelectedOrder(null);

        setChatSessions([]);

        setActivePage("orders");

        setSessionError("");

    };


    // ========================================================
    // NAVIGATION
    // ========================================================

    const handleMyOrders = () => {

        setActivePage("orders");

    };


    const handleOrderSupport = (order) => {

        const chatKey = `order-${order.order_id}`;

        setChatSessions(previous => {

            const existing = previous.find(
                session => session.key === chatKey
            );

            if (existing) {

                return previous.map(session =>

                    session.key === chatKey

                        ? { ...session, order }

                        : session

                );

            }

            return [

                ...previous,

                {
                    key: chatKey,
                    order
                }

            ];

        });

        setSelectedOrder(order);

        setActivePage("chat");

    };


    const handleGeneralSupport = () => {

        setChatSessions(previous => {

            if (
                previous.some(
                    session => session.key === "general"
                )
            ) {

                return previous;

            }

            return [

                ...previous,

                {
                    key: "general",
                    order: null
                }

            ];

        });

        setSelectedOrder(null);

        setActivePage("chat");

    };


    const activeChatKey = selectedOrder

        ? `order-${selectedOrder.order_id}`

        : "general";


    // ========================================================
    // INITIAL SESSION LOADING SCREEN
    // ========================================================

    if (initializing) {

        return (

            <div className="session-loading-screen">

                <div className="session-loading-icon">

                    <Bot size={38} />

                </div>

                <h2>Support AI</h2>

                <div className="session-loading-message">

                    <LoaderCircle
                        size={18}
                        className="spinner"
                    />

                    Verifying your session...

                </div>

            </div>

        );

    }


    // ========================================================
    // SESSION CONNECTION ERROR
    // ========================================================

    if (sessionError) {

        return (

            <div className="session-loading-screen">

                <AlertCircle size={38} />

                <h2>Connection unavailable</h2>

                <p>{sessionError}</p>

                <button
                    className="session-retry-button"
                    onClick={() =>
                        setSessionAttempt(previous => previous + 1)
                    }
                >

                    Try again

                </button>

                <button
                    className="session-retry-button"
                    onClick={handleLogout}
                >

                    Back to login

                </button>

            </div>

        );

    }


    // ========================================================
    // LOGIN PAGE
    // ========================================================

    if (!customer) {

        return (

            <Login onLogin={handleLogin} />

        );

    }


    // ========================================================
    // AUTHENTICATED CUSTOMER PORTAL
    // ========================================================

    return (

        <div className="app-layout">

            <aside className="sidebar">


                {/* BRAND */}

                <div className="brand">

                    <div className="brand-icon">

                        <Bot size={28} />

                    </div>

                    <div>

                        <h2>Support AI</h2>

                        <span>Customer Portal</span>

                    </div>

                </div>


                {/* NAVIGATION */}

                <div className="navigation-label">

                    WORKSPACE

                </div>

                <nav className="navigation">

                    <button
                        className={`nav-button ${
                            activePage === "orders"
                                ? "active"
                                : ""
                        }`}
                        onClick={handleMyOrders}
                    >

                        <Package size={20} />

                        My Orders

                    </button>


                    <button
                        className={`nav-button ${
                            activePage === "chat"
                                ? "active"
                                : ""
                        }`}
                        onClick={handleGeneralSupport}
                    >

                        <MessageSquare size={20} />

                        Chat with Support

                    </button>

                </nav>


                {/* SIDEBAR BOTTOM */}

                <div className="sidebar-bottom">


                    {/* SYSTEM INFORMATION */}

                    <div className="system-info">

                        <h4>System Architecture</h4>

                        <p>

                            <Workflow size={16} />

                            LangGraph orchestration

                        </p>

                        <p>

                            <Database size={16} />

                            PostgreSQL persistence

                        </p>

                        <p>

                            <Bot size={16} />

                            Ollama Llama 3.2

                        </p>

                    </div>


                    {/* BACKEND CONNECTION STATUS */}

                    <div className="connection-status">

                        <Activity size={18} />

                        <span
                            className={`connection-dot ${
                                online === true
                                    ? "online"
                                    : online === false
                                        ? "offline"
                                        : ""
                            }`}
                        />

                        {online === null

                            ? "Connecting..."

                            : online

                                ? "Backend Online"

                                : "Backend Offline"

                        }

                    </div>


                    {/* CUSTOMER ACCOUNT */}

                    <div className="sidebar-account">

                        <div className="sidebar-account-avatar">

                            <UserCircle size={27} />

                        </div>

                        <div className="sidebar-account-details">

                            <strong>

                                {customer.name}

                            </strong>

                            <span>

                                {customer.email}

                            </span>

                        </div>

                    </div>


                    {/* LOGOUT */}

                    <button
                        className="sidebar-logout-button"
                        onClick={handleLogout}
                    >

                        <LogOut size={18} />

                        Sign out

                    </button>

                </div>

            </aside>


            {/* MAIN WORKSPACE */}

            <main className="main-content">


                {/* MY ORDERS */}

                {activePage === "orders" && (

                    <MyOrders

                        customer={customer}

                        onOrderSupport={handleOrderSupport}

                        onGeneralSupport={handleGeneralSupport}

                    />

                )}


                {/* CUSTOMER CHAT SESSIONS */}

                {chatSessions.map(session => (

                    <div
                        key={session.key}
                        hidden={
                            activePage !== "chat" ||
                            activeChatKey !== session.key
                        }
                    >

                        <CustomerChat

                            customer={customer}

                            selectedOrder={session.order}

                            onBack={handleMyOrders}

                        />

                    </div>

                ))}

            </main>

        </div>

    );

}