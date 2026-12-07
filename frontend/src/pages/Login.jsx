import { useState } from "react";

import {
    Bot,
    ShieldCheck,
    Package,
    Truck,
    CreditCard,
    MessageCircle,
    Mail,
    LockKeyhole,
    Eye,
    EyeOff,
    ArrowRight,
    LoaderCircle,
    AlertCircle
} from "lucide-react";

import { loginCustomer } from "../services/api";

import "./Login.css";


export default function Login({ onLogin }) {

    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [showPassword, setShowPassword] = useState(false);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");


    const handleLogin = async (event) => {

        event.preventDefault();

        if (loading) return;

        setError("");
        setLoading(true);

        try {

            const result = await loginCustomer(
                email.trim(),
                password
            );

            onLogin(result.user);

        } catch (err) {

            if (err.response?.status === 401) {

                setError("Incorrect email or password.");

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
                        <Bot size={25} />
                    </div>

                    <span>Support AI</span>

                </div>


                <div className="login-brand-content">

                    {/* ORBIT GRAPHIC */}

                    <div
                        className="login-illustration"
                        aria-hidden="true"
                    >

                        <div className="orbit orbit-outer" />
                        <div className="orbit orbit-inner" />

                        <div className="orbit-line horizontal" />
                        <div className="orbit-line vertical" />

                        <div className="orbit-center">
                            <Bot size={58} strokeWidth={1.5} />
                        </div>

                        <div className="orbit-item orbit-top">
                            <Package size={26} />
                        </div>

                        <div className="orbit-item orbit-right">
                            <Truck size={26} />
                        </div>

                        <div className="orbit-item orbit-bottom">
                            <CreditCard size={26} />
                        </div>

                        <div className="orbit-item orbit-left">
                            <MessageCircle size={26} />
                        </div>

                    </div>


                    <div className="login-brand-copy">

                        <span className="login-eyebrow">
                            INTELLIGENT CUSTOMER EXPERIENCE
                        </span>

                        <h1>
                            Support that actually
                            <span> understands.</span>
                        </h1>

                        <p>
                            Track your orders, resolve payment issues
                            and get intelligent assistance whenever
                            you need it.
                        </p>

                    </div>


                    <div className="login-feature-list">

                        <div className="login-feature">
                            <Package size={17} />
                            Order tracking
                        </div>

                        <div className="login-feature">
                            <MessageCircle size={17} />
                            AI assistance
                        </div>

                        <div className="login-feature">
                            <ShieldCheck size={17} />
                            Secure access
                        </div>

                    </div>

                </div>


                <div className="login-brand-footer">
                    Powered by Agentic AI
                </div>

            </section>


            {/* RIGHT LOGIN PANEL */}

            <section className="login-form-panel">

                <div className="login-form-wrapper">

                    <span className="login-portal-label">
                        CUSTOMER PORTAL
                    </span>

                    <h2>Welcome back.</h2>

                    <p className="login-description">
                        Sign in to manage your orders and get support.
                    </p>


                    <form
                        className="login-form"
                        onSubmit={handleLogin}
                    >

                        <div className="login-field">

                            <label htmlFor="email">
                                Email address
                            </label>

                            <div className="login-input-wrapper">

                                <Mail size={19} />

                                <input
                                    id="email"
                                    type="email"
                                    placeholder="you@example.com"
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
                                        setShowPassword(!showPassword)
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


                        {error && (

                            <div className="login-error" role="alert">
                                <AlertCircle size={18} />
                                <span>{error}</span>
                            </div>

                        )}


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
                                    Sign in
                                    <ArrowRight size={19} />
                                </>

                            )}

                        </button>

                    </form>


                    <div className="login-security-note">

                        <ShieldCheck size={17} />

                        <span>
                            Secure customer access
                        </span>

                    </div>

                </div>

            </section>

        </div>

    );

}