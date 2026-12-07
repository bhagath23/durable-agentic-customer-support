import { useState, useRef, useEffect } from "react";

import {
    Bot,
    User,
    Send,
    LoaderCircle,
    Database,
    Globe,
    Clock,
    Package,
    MessageSquare,
    CheckCircle,
    XCircle,
    AlertCircle,
    ArrowLeft,
    CreditCard,
    Truck
} from "lucide-react";

import ReactMarkdown from "react-markdown";

import {
    sendMessage,
    getChatStatus
} from "../services/api";


const ORDER_SUGGESTIONS = [
    "Where is my order?",
    "What is my payment status?",
    "I want a refund for my order.",
    "Are there any shipping disruptions in India?"
];


const GENERAL_SUGGESTIONS = [
    "How can I request a refund?",
    "What causes payment failures?",
    "How can I track my orders?",
    "Are there any shipping disruptions in India?"
];


const POLLING_INTERVAL = 5000;


export default function CustomerChat({
    customer,
    selectedOrder = null,
    onBack
}) {

    const [message, setMessage] = useState("");
    const [messages, setMessages] = useState([]);
    const [loading, setLoading] = useState(false);
    const [conversationId, setConversationId] = useState(null);

    const messagesEndRef = useRef(null);
    const messagesRef = useRef([]);
    const sendingRef = useRef(false);

    const orderId = selectedOrder?.order_id ?? null;

    const suggestions = selectedOrder
        ? ORDER_SUGGESTIONS
        : GENERAL_SUGGESTIONS;


    // ========================================================
    // KEEP MESSAGE REFERENCE UPDATED
    // ========================================================

    useEffect(() => {

        messagesRef.current = messages;

        messagesEndRef.current?.scrollIntoView({
            behavior: "smooth"
        });

    }, [messages, loading]);


    // ========================================================
    // AUTOMATIC REFUND STATUS POLLING
    // ========================================================

    useEffect(() => {

        let active = true;
        let polling = false;

        const pollPendingRequests = async () => {

            if (!active || polling) return;

            const pendingMessages = messagesRef.current.filter(
                item =>
                    item.metadata?.thread_id &&
                    (
                        item.metadata.status === "approval_pending" ||
                        item.metadata.status === "processing"
                    )
            );

            if (pendingMessages.length === 0) return;

            polling = true;

            try {

                await Promise.all(

                    pendingMessages.map(async item => {

                        const threadId = item.metadata.thread_id;

                        try {

                            const result = await getChatStatus(
                                threadId
                            );

                            if (!active) return;

                            setMessages(previous => {

                                let changed = false;

                                const updated = previous.map(existing => {

                                    if (
                                        existing.metadata?.thread_id
                                        !== threadId
                                    ) {
                                        return existing;
                                    }

                                    const oldMetadata =
                                        existing.metadata;

                                    const updatedMetadata = {

                                        ...oldMetadata,
                                        ...result,

                                        approval_details:
                                            result.approval_details ??
                                            oldMetadata.approval_details

                                    };

                                    const updatedContent =
                                        result.response ??
                                        existing.content;

                                    if (
                                        JSON.stringify(updatedMetadata) ===
                                        JSON.stringify(oldMetadata) &&
                                        updatedContent === existing.content
                                    ) {
                                        return existing;
                                    }

                                    changed = true;

                                    return {

                                        ...existing,

                                        content: updatedContent,

                                        metadata: updatedMetadata,

                                        error: result.status === "failed"

                                    };

                                });

                                return changed ? updated : previous;

                            });

                        } catch (error) {

                            console.error(
                                "Unable to retrieve chat status:",
                                threadId,
                                error
                            );

                        }

                    })

                );

            } finally {

                polling = false;

            }

        };


        const intervalId = setInterval(
            pollPendingRequests,
            POLLING_INTERVAL
        );


        return () => {

            active = false;
            clearInterval(intervalId);

        };

    }, []);


    // ========================================================
    // SEND CUSTOMER MESSAGE
    // ========================================================

    const handleSend = async (text) => {

        const input = text.trim();

        if (!input || sendingRef.current) return;

        sendingRef.current = true;

        setMessages(previous => [

            ...previous,

            {
                role: "user",
                content: input
            }

        ]);

        setMessage("");
        setLoading(true);

        try {

            const result = await sendMessage(

                input,

                orderId,

                conversationId

            );


            // Keep subsequent messages in the same conversation.

            if (result.conversation_id) {

                setConversationId(result.conversation_id);

            }


            setMessages(previous => [

                ...previous,

                {

                    role: "assistant",

                    content: result.response,

                    metadata: result,

                    error: result.status === "failed"

                }

            ]);

        } catch (error) {

            let errorMessage =
                "Unable to process your request. " +
                "Please check the backend connection and try again.";

            if (error.response?.status === 401) {

                errorMessage =
                    "Your session has expired. Please sign in again.";

            } else if (error.response?.status === 404) {

                errorMessage =
                    "The selected order or conversation is unavailable.";

            } else if (error.response?.status === 403) {

                errorMessage =
                    "You do not have permission to perform this action.";

            }

            setMessages(previous => [

                ...previous,

                {

                    role: "assistant",

                    content: errorMessage,

                    error: true

                }

            ]);

        } finally {

            sendingRef.current = false;
            setLoading(false);

        }

    };


    const handleSubmit = (event) => {

        event.preventDefault();

        handleSend(message);

    };


    // ========================================================
    // FORMAT HELPERS
    // ========================================================

    const formatStatus = (status) => {

        return status
            ? status.replaceAll("_", " ")
            : "Unknown";

    };


    const formatAmount = (amount) => {

        return Number(amount).toLocaleString("en-IN", {
            style: "currency",
            currency: "INR"
        });

    };


    // ========================================================
    // REFUND STATUS COMPONENT
    // ========================================================

    const renderRefundStatus = (metadata) => {

        if (!metadata) return null;

        const status = metadata.status;
        const refundStatus = metadata.refund_status;

        const approvalId =
            metadata.approval_id ??
            metadata.approval_details?.approval_id;

        const amount =
            metadata.approval_details?.amount;


        // WAITING FOR HUMAN APPROVAL

        if (status === "approval_pending") {

            return (

                <div className="approval-notice">

                    <Clock size={20} />

                    <div>

                        <strong>
                            Human approval required
                        </strong>

                        <p>
                            Your request is awaiting review
                            by a support admin.
                        </p>

                        <p>Approval ID: {approvalId}</p>

                        {amount != null && (
                            <p>Amount: {formatAmount(amount)}</p>
                        )}

                        <p>
                            Checking for updates automatically...
                        </p>

                    </div>

                </div>

            );

        }


        // WORKFLOW PROCESSING

        if (status === "processing") {

            return (

                <div className="approval-notice">

                    <LoaderCircle
                        size={20}
                        className="spinner"
                    />

                    <div>

                        <strong>
                            Processing your request
                        </strong>

                        <p>
                            Please wait while the workflow completes.
                        </p>

                    </div>

                </div>

            );

        }


        // WORKFLOW ERROR

        if (status === "failed") {

            return (

                <div
                    className="approval-notice"
                    style={{
                        background: "rgba(239, 68, 68, 0.12)",
                        borderColor: "#ef4444",
                        color: "#f87171"
                    }}
                >

                    <AlertCircle size={20} />

                    <div>

                        <strong>Workflow failed</strong>

                        <p>
                            Please contact customer support.
                        </p>

                    </div>

                </div>

            );

        }


        // REFUND SUCCEEDED

        if (refundStatus === "succeeded") {

            return (

                <div
                    className="approval-notice"
                    style={{
                        background: "rgba(34, 197, 94, 0.12)",
                        borderColor: "#22c55e",
                        color: "#4ade80"
                    }}
                >

                    <CheckCircle size={20} />

                    <div>

                        <strong>Refund successful</strong>

                        <p>
                            Your refund has been successfully processed.
                        </p>

                        <p>Approval ID: {approvalId}</p>

                        <p>Refund ID: {metadata.refund_id}</p>

                        {amount != null && (
                            <p>Amount: {formatAmount(amount)}</p>
                        )}

                        <p>Status: Succeeded</p>

                    </div>

                </div>

            );

        }


        // REFUND REJECTED

        if (refundStatus === "rejected") {

            return (

                <div
                    className="approval-notice"
                    style={{
                        background: "rgba(239, 68, 68, 0.12)",
                        borderColor: "#ef4444",
                        color: "#f87171"
                    }}
                >

                    <XCircle size={20} />

                    <div>

                        <strong>Refund rejected</strong>

                        <p>
                            Your refund request was rejected
                            during human review.
                        </p>

                        <p>Approval ID: {approvalId}</p>

                    </div>

                </div>

            );

        }


        // REFUND FAILED

        if (refundStatus === "failed") {

            return (

                <div
                    className="approval-notice"
                    style={{
                        background: "rgba(239, 68, 68, 0.12)",
                        borderColor: "#ef4444",
                        color: "#f87171"
                    }}
                >

                    <AlertCircle size={20} />

                    <div>

                        <strong>Refund failed</strong>

                        <p>
                            We were unable to complete your refund.
                            Please contact customer support.
                        </p>

                    </div>

                </div>

            );

        }


        // REFUND STILL PROCESSING

        if (refundStatus === "processing") {

            return (

                <div className="approval-notice">

                    <Clock size={20} />

                    <div>

                        <strong>Refund processing</strong>

                        <p>
                            The refund has not been confirmed
                            by the payment provider.
                        </p>

                    </div>

                </div>

            );

        }

        return null;

    };


    // ========================================================
    // CUSTOMER CHAT UI
    // ========================================================

    return (

        <div className="customer-dashboard">


            {/* BACK TO ORDERS */}

            <button
                className="chat-back-button"
                onClick={onBack}
                disabled={loading}
            >

                <ArrowLeft size={17} />

                Back to My Orders

            </button>


            {/* HEADER */}

            <div className="page-header">

                <div>

                    <h1>

                        {selectedOrder
                            ? `Support for Order #${orderId}`
                            : "Customer Support"
                        }

                    </h1>

                    <p>

                        {selectedOrder
                            ? "Get assistance with this specific order."
                            : "AI-powered assistance for your questions."
                        }

                    </p>

                </div>

                <span className="status-badge">

                    <Bot size={16} />

                    AI Assistant

                </span>

            </div>


            {/* SELECTED ORDER INFORMATION */}

            {selectedOrder ? (

                <div className="chat-order-context">

                    <div className="chat-context-header">

                        <div className="chat-context-icon">

                            <Package size={24} />

                        </div>

                        <div>

                            <h3>Order #{orderId}</h3>

                            <span>Selected order</span>

                        </div>

                        <strong className="chat-context-amount">

                            {formatAmount(selectedOrder.amount)}

                        </strong>

                    </div>


                    <div className="chat-context-details">

                        <div>

                            <Package size={17} />

                            <span>Order</span>

                            <strong>
                                {formatStatus(selectedOrder.order_status)}
                            </strong>

                        </div>

                        <div>

                            <CreditCard size={17} />

                            <span>Payment</span>

                            <strong>
                                {formatStatus(selectedOrder.payment_status)}
                            </strong>

                        </div>

                        <div>

                            <Truck size={17} />

                            <span>Shipping</span>

                            <strong>
                                {formatStatus(selectedOrder.shipping_status)}
                            </strong>

                        </div>

                    </div>

                </div>

            ) : (

                <div className="general-chat-context">

                    <MessageSquare size={22} />

                    <div>

                        <strong>General Support</strong>

                        <p>
                            For order-specific assistance, select an order
                            from My Orders.
                        </p>

                    </div>

                </div>

            )}


            {/* CHAT WINDOW */}

            <div className="chat-container">

                <div className="chat-messages">

                    {messages.length === 0 && (

                        <div className="welcome-screen">

                            <div className="welcome-icon">

                                <MessageSquare size={36} />

                            </div>

                            <h2>

                                Hi, {customer?.name?.split(" ")[0] || "there"}!

                            </h2>

                            <p>

                                {selectedOrder
                                    ? `How can I help you with order #${orderId}?`
                                    : "How can I help you today?"
                                }

                            </p>

                            <div className="suggestion-grid">

                                {suggestions.map(text => (

                                    <button
                                        key={text}
                                        className="suggestion-button"
                                        disabled={loading}
                                        onClick={() => handleSend(text)}
                                    >

                                        {text}

                                    </button>

                                ))}

                            </div>

                        </div>

                    )}


                    {/* CHAT MESSAGES */}

                    {messages.map((item, index) => (

                        <div
                            key={index}
                            className={`message-row ${item.role}`}
                        >

                            <div className="message-avatar">

                                {item.role === "user"
                                    ? <User size={20} />
                                    : <Bot size={20} />
                                }

                            </div>

                            <div className="message-body">

                                <div className="message-author">

                                    {item.role === "user"
                                        ? "You"
                                        : "Support Agent"
                                    }

                                </div>

                                <div
                                    className={`message-content ${
                                        item.error ? "error" : ""
                                    }`}
                                >

                                    <ReactMarkdown>

                                        {item.content}

                                    </ReactMarkdown>

                                </div>


                                {/* AGENT METADATA */}

                                {item.metadata && (

                                    <div className="agent-metadata">

                                        {item.metadata.issue_type && (

                                            <span className="metadata-badge">

                                                <Package size={14} />

                                                {item.metadata.issue_type
                                                    .replaceAll("_", " ")}

                                            </span>

                                        )}

                                        {item.metadata.search_mode && (

                                            <span className="metadata-badge">

                                                {item.metadata.search_mode
                                                    === "internal"
                                                    ? <Database size={14} />
                                                    : <Globe size={14} />
                                                }

                                                {item.metadata.search_mode}
                                                {" search"}

                                            </span>

                                        )}

                                        {item.metadata.refund_status && (

                                            <span className="metadata-badge">

                                                Refund:{" "}
                                                {item.metadata.refund_status}

                                            </span>

                                        )}

                                    </div>

                                )}


                                {/* DYNAMIC REFUND STATUS */}

                                {renderRefundStatus(item.metadata)}

                            </div>

                        </div>

                    ))}


                    {/* LOADING INDICATOR */}

                    {loading && (

                        <div className="message-row assistant">

                            <div className="message-avatar">

                                <Bot size={20} />

                            </div>

                            <div className="loading-message">

                                <LoaderCircle
                                    size={18}
                                    className="spinner"
                                />

                                Agent is processing your request...

                            </div>

                        </div>

                    )}

                    <div ref={messagesEndRef} />

                </div>


                {/* MESSAGE INPUT */}

                <form
                    className="chat-input-container"
                    onSubmit={handleSubmit}
                >

                    <input
                        type="text"
                        placeholder={
                            selectedOrder
                                ? `Ask about order #${orderId}...`
                                : "How can we help you?"
                        }
                        value={message}
                        maxLength={2000}
                        disabled={loading}
                        onChange={event =>
                            setMessage(event.target.value)
                        }
                    />

                    <button
                        type="submit"
                        className="send-button"
                        disabled={loading || !message.trim()}
                        aria-label="Send message"
                    >

                        {loading
                            ? <LoaderCircle
                                size={20}
                                className="spinner"
                              />
                            : <Send size={20} />
                        }

                    </button>

                </form>

            </div>


            <p className="dashboard-footer">

                Powered by LangGraph, Ollama, PostgreSQL and Tavily

            </p>

        </div>

    );

}