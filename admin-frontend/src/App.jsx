import { useState, useEffect } from "react";

import {
    Bot,
    ShieldCheck,
    Activity,
    Database,
    Workflow,
    LogOut,
    UserCircle,
    LoaderCircle,
    AlertCircle
} from "lucide-react";

import Login from "./pages/Login";
import AdminDashboard from "./components/AdminDashboard";

import {
    checkHealth,
    getCurrentAdmin,
    getToken,
    logout
} from "./services/api";

import "./App.css";


export default function App() {

    const [admin, setAdmin] = useState(null);
    const [initializing, setInitializing] = useState(true);
    const [sessionError, setSessionError] = useState("");
    const [sessionAttempt, setSessionAttempt] = useState(0);
    const [online, setOnline] = useState(null);


    // ========================================================
    // ADMIN LOGOUT
    // ========================================================

    const handleLogout = () => {

        logout();

        setAdmin(null);
        setSessionError("");
        setInitializing(false);

    };


    // ========================================================
    // HANDLE EXPIRED JWT
    // ========================================================

    useEffect(() => {

        const handleSessionExpired = () => {

            logout();

            setAdmin(null);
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
    // RESTORE ADMIN SESSION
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

                const result = await getCurrentAdmin();

                if (active && getToken() === token) {

                    setAdmin(result);

                }

            } catch (error) {

                if (!active) return;

                const status = error.response?.status;

                if (status === 401 || status === 403) {

                    logout();
                    setAdmin(null);

                } else {

                    setSessionError(
                        "Unable to verify your admin session. " +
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
    // SUCCESSFUL ADMIN LOGIN
    // ========================================================

    const handleLogin = (adminData) => {

        setAdmin(adminData);
        setSessionError("");

    };


    // ========================================================
    // SESSION LOADING SCREEN
    // ========================================================

    if (initializing) {

        return (

            <div className="session-loading-screen">

                <div className="session-loading-icon">

                    <ShieldCheck size={38} />

                </div>

                <h2>Support AI Admin</h2>

                <div className="session-loading-message">

                    <LoaderCircle
                        size={18}
                        className="spinner"
                    />

                    Verifying administrator session...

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
    // ADMIN LOGIN PAGE
    // ========================================================

    if (!admin) {

        return <Login onLogin={handleLogin} />;

    }


    // ========================================================
    // AUTHENTICATED ADMIN PORTAL
    // ========================================================

    return (

        <div className="app-layout">

            <aside className="sidebar">


                {/* BRAND */}

                <div className="brand">

                    <div className="brand-icon">

                        <ShieldCheck size={28} />

                    </div>

                    <div>

                        <h2>Support AI</h2>

                        <span>Admin Portal</span>

                    </div>

                </div>


                {/* NAVIGATION */}

                <div className="navigation-label">

                    ADMIN WORKSPACE

                </div>

                <nav className="navigation">

                    <button
                        className="nav-button active"
                        onClick={() =>
                            window.scrollTo({
                                top: 0,
                                behavior: "smooth"
                            })
                        }
                    >

                        <ShieldCheck size={20} />

                        Admin Dashboard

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


                    {/* BACKEND STATUS */}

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


                    {/* ADMIN ACCOUNT */}

                    <div className="sidebar-account">

                        <div className="sidebar-account-avatar">

                            <UserCircle size={27} />

                        </div>

                        <div className="sidebar-account-details">

                            <strong>

                                {admin.name}

                            </strong>

                            <span>

                                {admin.email}

                            </span>

                            <span className="admin-role-label">

                                Administrator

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


            {/* ADMIN DASHBOARD */}

            <main className="main-content">

                <AdminDashboard admin={admin} />

            </main>

        </div>

    );

}