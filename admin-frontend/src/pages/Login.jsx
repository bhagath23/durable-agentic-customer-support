import { useState } from "react";

import {
    ShieldCheck,
    CheckCircle,
    CreditCard,
    RotateCcw,
    ClipboardList,
    Mail,
    LockKeyhole,
    Eye,
    EyeOff,
    ArrowRight,
    LoaderCircle,
    AlertCircle
} from "lucide-react";

import { loginAdmin } from "../services/api";

import "./Login.css";


export default function Login({ onLogin }) {

    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [showPassword, setShowPassword] = useState(false);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");


    // ========================================================
    // ADMIN AUTHENTICATION
    // ========================================================

    const handleLogin = async (event) => {

        event.preventDefault();

        if (loading) return;

        setError("");
        setLoading(true);

        try {

            const result = await loginAdmin(
                email.trim(),
                password
            );

            onLogin(result.user);

        } catch (err) {

            if (err.response?.status === 401) {

                setError("Incorrect admin email or password.");

            } else if (err.response?.status === 403) {

                setError("Administrator access is required.");

            } else if (!err.response) {

                setError(
                    "Unable to connect to the server. Please try again."
                );

            } else {

                setError("Unable to sign in. Please try again.");

            }

        } finally {

            setLoading(false);

        }

    };


    return (

        <div className="login-page">


            {/* LEFT BRAND PANEL */}

            <section className="login-brand-panel">

                <div className="login-brand">

                    <div className="login-brand-icon">

                        <ShieldCheck size={25} />

                    </div>

                    <span>Support AI</span>

                </div>


                <div className="login-brand-content">


                    {/* ADMIN ORBIT GRAPHIC */}

                    <div
                        className="login-illustration"
                        aria-hidden="true"
                    >

                        <div className="orbit orbit-outer" />

                        <div className="orbit orbit-inner" />

                        <div className="orbit-line horizontal" />

                        <div className="orbit-line vertical" />


                        <div className="orbit-center">

                            <ShieldCheck
                                size={58}
                                strokeWidth={1.5}
                            />

                        </div>


                        <div className="orbit-item orbit-top">

                            <CheckCircle size={26} />

                        </div>


                        <div className="orbit-item orbit-right">

                            <CreditCard size={26} />

                        </div>


                        <div className="orbit-item orbit-bottom">

                            <RotateCcw size={26} />

                        </div>


                        <div className="orbit-item orbit-left">

                            <ClipboardList size={26} />

                        </div>

                    </div>


                    {/* ADMIN BRAND CONTENT */}

                    <div className="login-brand-copy">

                        <span className="login-eyebrow">

                            INTELLIGENT SUPPORT OPERATIONS

                        </span>

                        <h1>

                            Human oversight.

                            <span> Intelligent automation.</span>

                        </h1>

                        <p>

                            Manage refund approvals, monitor agent
                            workflows and maintain reliable
                            customer support.

                        </p>

                    </div>


                    {/* ADMIN FEATURES */}

                    <div className="login-feature-list">

                        <div className="login-feature">

                            <CheckCircle size={17} />

                            Human approvals

                        </div>

                        <div className="login-feature">

                            <CreditCard size={17} />

                            Refund management

                        </div>

                        <div className="login-feature">

                            <RotateCcw size={17} />

                            Workflow recovery

                        </div>

                    </div>

                </div>


                <div className="login-brand-footer">

                    Powered by Durable Agentic AI

                </div>

            </section>


            {/* RIGHT LOGIN PANEL */}

            <section className="login-form-panel">

                <div className="login-form-wrapper">

                    <span className="login-portal-label">

                        ADMIN PORTAL

                    </span>

                    <h2>Administrator login.</h2>

                    <p className="login-description">

                        Sign in to manage support operations
                        and review agent actions.

                    </p>


                    <form
                        className="login-form"
                        onSubmit={handleLogin}
                    >


                        {/* EMAIL FIELD */}

                        <div className="login-field">

                            <label htmlFor="email">

                                Admin email

                            </label>

                            <div className="login-input-wrapper">

                                <Mail size={19} />

                                <input
                                    id="email"
                                    type="email"
                                    placeholder="admin@support.com"
                                    value={email}
                                    onChange={(event) =>
                                        setEmail(event.target.value)
                                    }
                                    autoComplete="email"
                                    required
                                    disabled={loading}
                                />

                            </div>

                        </div>


                        {/* PASSWORD FIELD */}

                        <div className="login-field">

                            <label htmlFor="password">

                                Password

                            </label>

                            <div className="login-input-wrapper">

                                <LockKeyhole size={19} />

                                <input
                                    id="password"
                                    type={
                                        showPassword
                                            ? "text"
                                            : "password"
                                    }
                                    placeholder="Enter your password"
                                    value={password}
                                    onChange={(event) =>
                                        setPassword(event.target.value)
                                    }
                                    autoComplete="current-password"
                                    required
                                    disabled={loading}
                                />

                                <button
                                    type="button"
                                    className="login-password-toggle"
                                    onClick={() =>
                                        setShowPassword(previous => !previous)
                                    }
                                    aria-label={
                                        showPassword
                                            ? "Hide password"
                                            : "Show password"
                                    }
                                >

                                    {showPassword

                                        ? <EyeOff size={18} />

                                        : <Eye size={18} />

                                    }

                                </button>

                            </div>

                        </div>


                        {/* LOGIN ERROR */}

                        {error && (

                            <div
                                className="login-error"
                                role="alert"
                            >

                                <AlertCircle size={18} />

                                <span>{error}</span>

                            </div>

                        )}


                        {/* LOGIN BUTTON */}

                        <button
                            type="submit"
                            className="login-submit"
                            disabled={loading}
                        >

                            {loading ? (

                                <>

                                    <LoaderCircle
                                        size={19}
                                        className="login-spinner"
                                    />

                                    Signing in...

                                </>

                            ) : (

                                <>

                                    Sign in as Admin

                                    <ArrowRight size={19} />

                                </>

                            )}

                        </button>

                    </form>


                    {/* SECURITY NOTE */}

                    <div className="login-security-note">

                        <ShieldCheck size={17} />

                        <span>

                            Authorized administrators only

                        </span>

                    </div>

                </div>

            </section>

        </div>

    );

}