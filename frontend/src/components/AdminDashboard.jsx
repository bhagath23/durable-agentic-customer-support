import { useState, useEffect, useCallback } from "react";

import {
    ShieldCheck,
    RefreshCw,
    CheckCircle,
    XCircle,
    Clock,
    LoaderCircle,
    AlertCircle,
    RotateCcw,
    Inbox,
    History,
    ChevronLeft,
    ChevronRight
} from "lucide-react";

import {
    getPendingApprovals,
    reviewApproval,
    runRecovery,
    getApprovalHistory
} from "../services/api";


const PAGE_SIZE = 10;


const formatDate = (value) => {

    if (!value) return "—";

    return new Date(value).toLocaleString("en-IN");

};


const formatAmount = (amount) => {

    if (amount == null) return "—";

    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR"
    }).format(amount);

};


export default function AdminDashboard() {

    const [approvals, setApprovals] = useState([]);
    const [reviewerId, setReviewerId] = useState("1");

    const [loading, setLoading] = useState(true);
    const [processingId, setProcessingId] = useState(null);

    const [recovering, setRecovering] = useState(false);
    const [recoveryResult, setRecoveryResult] = useState(null);

    const [error, setError] = useState("");
    const [success, setSuccess] = useState("");


    // APPROVAL HISTORY STATE

    const [history, setHistory] = useState([]);
    const [historyLoading, setHistoryLoading] = useState(true);
    const [historyError, setHistoryError] = useState("");

    const [historyFilter, setHistoryFilter] = useState("all");
    const [historyPage, setHistoryPage] = useState(0);
    const [historyTotal, setHistoryTotal] = useState(0);

    const [approvedCount, setApprovedCount] = useState(null);
    const [rejectedCount, setRejectedCount] = useState(null);

    const [historyVersion, setHistoryVersion] = useState(0);


    // ==================================================
    // FETCH PENDING APPROVALS
    // ==================================================

    const fetchApprovals = useCallback(async () => {

        setLoading(true);

        try {

            const data = await getPendingApprovals();

            const items = Array.isArray(data)
                ? data
                : data.approvals ?? data.pending_approvals;

            if (!Array.isArray(items)) {
                throw new Error("Unexpected approval response.");
            }

            setApprovals(items);

        } catch {

            setError("Unable to load pending approvals.");

        } finally {

            setLoading(false);

        }

    }, []);


    useEffect(() => {

        fetchApprovals();

    }, [fetchApprovals]);


    // ==================================================
    // FETCH APPROVAL HISTORY
    // ==================================================

    useEffect(() => {

        let active = true;

        const fetchHistory = async () => {

            setHistoryLoading(true);
            setHistoryError("");

            try {

                const data = await getApprovalHistory(
                    historyFilter,
                    PAGE_SIZE,
                    historyPage * PAGE_SIZE
                );

                if (!active) return;

                if (!Array.isArray(data.history)) {
                    throw new Error("Unexpected history response.");
                }

                setHistory(data.history);
                setHistoryTotal(data.total);

            } catch {

                if (!active) return;

                setHistoryError(
                    "Unable to load approval history."
                );

            } finally {

                if (active) {
                    setHistoryLoading(false);
                }

            }

        };

        fetchHistory();

        return () => {
            active = false;
        };

    }, [
        historyFilter,
        historyPage,
        historyVersion
    ]);


    // ==================================================
    // FETCH TOTAL APPROVED AND REJECTED COUNTS
    // ==================================================

    useEffect(() => {

        let active = true;

        const fetchCounts = async () => {

            try {

                const [approved, rejected] = await Promise.all([

                    getApprovalHistory("approved", 1, 0),

                    getApprovalHistory("rejected", 1, 0)

                ]);

                if (!active) return;

                setApprovedCount(approved.total);
                setRejectedCount(rejected.total);

            } catch {

                if (!active) return;

                setApprovedCount(null);
                setRejectedCount(null);

            }

        };

        fetchCounts();

        return () => {
            active = false;
        };

    }, [historyVersion]);


    // ==================================================
    // REFRESH DASHBOARD
    // ==================================================

    const refreshDashboard = async () => {

        setError("");

        setHistoryVersion(previous => previous + 1);

        await fetchApprovals();

    };


    // ==================================================
    // CHANGE HISTORY FILTER
    // ==================================================

    const handleHistoryFilter = (filter) => {

        setHistoryFilter(filter);
        setHistoryPage(0);

    };


    // ==================================================
    // APPROVE OR REJECT REFUND
    // ==================================================

    const handleReview = async (approvalId, decision) => {

        if (
            !Number.isInteger(Number(reviewerId)) ||
            Number(reviewerId) <= 0
        ) {

            setError("Enter a valid reviewer ID.");
            return;

        }

        const confirmed = window.confirm(
            `Are you sure you want to ${
                decision === "approved"
                    ? "approve"
                    : "reject"
            } this refund request?`
        );

        if (!confirmed) return;

        setProcessingId(approvalId);
        setError("");
        setSuccess("");

        try {

            const result = await reviewApproval(
                approvalId,
                String(reviewerId),
                decision
            );

            if (
                decision === "approved" &&
                result.refund_status === "succeeded"
            ) {

                setSuccess(
                    `Approval #${approvalId} approved. ` +
                    "Refund successfully processed."
                );

            } else if (decision === "rejected") {

                setSuccess(
                    `Approval #${approvalId} rejected. ` +
                    "Decision recorded successfully."
                );

            } else {

                setSuccess(
                    `Approval #${approvalId} approved. ` +
                    `Refund status: ${
                        result.refund_status ?? "Not confirmed"
                    }.`
                );

            }

        } catch {

            setError(
                "Review could not be confirmed. " +
                "Check the approval status before retrying."
            );

        } finally {

            await fetchApprovals();

            setHistoryPage(0);

            setHistoryVersion(
                previous => previous + 1
            );

            setProcessingId(null);

        }

    };


    // ==================================================
    // REFUND RECOVERY
    // ==================================================

    const handleRecovery = async () => {

        setRecovering(true);
        setRecoveryResult(null);
        setError("");
        setSuccess("");

        try {

            const result = await runRecovery();

            setRecoveryResult(result);

            setSuccess("Recovery operation completed.");

        } catch {

            setError("Refund recovery operation failed.");

        } finally {

            setHistoryVersion(
                previous => previous + 1
            );

            setRecovering(false);

        }

    };


    const busy =
        processingId !== null ||
        recovering ||
        loading;


    const totalPages = Math.max(
        1,
        Math.ceil(historyTotal / PAGE_SIZE)
    );


    // ==================================================
    // DASHBOARD
    // ==================================================

    return (

        <div className="admin-dashboard">

            {/* HEADER */}

            <div className="page-header">

                <div>

                    <h1>Admin Dashboard</h1>

                    <p>
                        Manage refund approvals, review decisions
                        and recover interrupted transactions.
                    </p>

                </div>

                <span className="status-badge">

                    <ShieldCheck size={16} />
                    Human-in-the-loop

                </span>

            </div>


            {/* STATISTICS */}

            <div className="stats-grid">

                <div className="stat-card">

                    <Clock size={24} />

                    <span>Pending Approvals</span>

                    <h2>
                        {loading ? "—" : approvals.length}
                    </h2>

                </div>

                <div className="stat-card">

                    <CheckCircle size={24} />

                    <span>Approved Requests</span>

                    <h2>{approvedCount ?? "—"}</h2>

                </div>

                <div className="stat-card">

                    <XCircle size={24} />

                    <span>Rejected Requests</span>

                    <h2>{rejectedCount ?? "—"}</h2>

                </div>

            </div>


            {/* NOTIFICATIONS */}

            {error && (

                <div className="notification error">

                    <AlertCircle size={18} />

                    {error}

                </div>

            )}

            {success && (

                <div className="notification success">

                    <CheckCircle size={18} />

                    {success}

                </div>

            )}


            {/* ADMIN CONTROLS */}

            <div className="admin-controls">

                <div className="input-group">

                    <label>Reviewer ID</label>

                    <input
                        type="number"
                        min="1"
                        value={reviewerId}
                        disabled={busy}
                        onChange={event =>
                            setReviewerId(event.target.value)
                        }
                    />

                </div>

                <button
                    className="secondary-button"
                    onClick={refreshDashboard}
                    disabled={busy}
                >

                    <RefreshCw
                        size={18}
                        className={loading ? "spinner" : ""}
                    />

                    Refresh

                </button>

            </div>


            {/* PENDING APPROVALS */}

            <section className="admin-section">

                <div className="section-header">

                    <h2>Pending Refund Approvals</h2>

                    <span>{approvals.length} requests</span>

                </div>

                {loading ? (

                    <div className="empty-state">

                        <LoaderCircle
                            size={32}
                            className="spinner"
                        />

                        <p>Loading pending approvals...</p>

                    </div>

                ) : approvals.length === 0 ? (

                    <div className="empty-state">

                        <Inbox size={40} />

                        <h3>No pending approvals</h3>

                        <p>
                            New refund requests will appear here.
                        </p>

                    </div>

                ) : (

                    <div className="approval-list">

                        {approvals.map(approval => (

                            <div
                                className="approval-card"
                                key={approval.approval_id}
                            >

                                <div className="approval-card-header">

                                    <h3>
                                        Approval #{approval.approval_id}
                                    </h3>

                                    <span className="pending-badge">

                                        <Clock size={14} />
                                        Pending

                                    </span>

                                </div>


                                <div className="approval-information">

                                    <p>

                                        <strong>Order ID:</strong>{" "}
                                        {approval.order_id}

                                    </p>

                                    <p>

                                        <strong>Action:</strong>{" "}
                                        {approval.proposed_action}

                                    </p>

                                    <p>

                                        <strong>Created:</strong>{" "}
                                        {formatDate(approval.created_at)}

                                    </p>

                                    <p className="thread-id">

                                        <strong>Thread ID:</strong>{" "}
                                        {approval.thread_id}

                                    </p>

                                </div>


                                <div className="approval-actions">

                                    <button
                                        className="approve-button"
                                        disabled={busy}
                                        onClick={() =>
                                            handleReview(
                                                approval.approval_id,
                                                "approved"
                                            )
                                        }
                                    >

                                        {processingId ===
                                            approval.approval_id
                                            ? <LoaderCircle
                                                size={18}
                                                className="spinner"
                                              />
                                            : <CheckCircle size={18} />
                                        }

                                        Approve

                                    </button>

                                    <button
                                        className="reject-button"
                                        disabled={busy}
                                        onClick={() =>
                                            handleReview(
                                                approval.approval_id,
                                                "rejected"
                                            )
                                        }
                                    >

                                        <XCircle size={18} />

                                        Reject

                                    </button>

                                </div>

                            </div>

                        ))}

                    </div>

                )}

            </section>


            {/* APPROVAL HISTORY */}

            <section className="admin-section">

                <div className="section-header">

                    <h2>Approval History</h2>

                    <History size={20} />

                </div>


                <div className="history-toolbar">

                    <div className="history-filters">

                        <button
                            className={`history-filter ${
                                historyFilter === "all"
                                    ? "active"
                                    : ""
                            }`}
                            onClick={() =>
                                handleHistoryFilter("all")
                            }
                        >

                            All decisions

                        </button>

                        <button
                            className={`history-filter ${
                                historyFilter === "approved"
                                    ? "active"
                                    : ""
                            }`}
                            onClick={() =>
                                handleHistoryFilter("approved")
                            }
                        >

                            Approved

                        </button>

                        <button
                            className={`history-filter ${
                                historyFilter === "rejected"
                                    ? "active"
                                    : ""
                            }`}
                            onClick={() =>
                                handleHistoryFilter("rejected")
                            }
                        >

                            Rejected

                        </button>

                    </div>

                    <span className="history-count">

                        {historyTotal} records

                    </span>

                </div>


                {historyLoading ? (

                    <div className="empty-state">

                        <LoaderCircle
                            size={28}
                            className="spinner"
                        />

                        <p>Loading approval history...</p>

                    </div>

                ) : historyError ? (

                    <div className="notification error">

                        <AlertCircle size={18} />

                        {historyError}

                        <button
                            className="secondary-button"
                            onClick={() =>
                                setHistoryVersion(
                                    previous => previous + 1
                                )
                            }
                        >

                            Retry

                        </button>

                    </div>

                ) : history.length === 0 ? (

                    <div className="empty-state">

                        <History size={36} />

                        <h3>No matching decisions</h3>

                        <p>
                            Reviewed refund requests will appear here.
                        </p>

                    </div>

                ) : (

                    <>

                        <div className="history-table-wrapper">

                            <table className="history-table">

                                <thead>

                                    <tr>

                                        <th>Approval</th>
                                        <th>Order</th>
                                        <th>Reviewer</th>
                                        <th>Decision</th>
                                        <th>Refund</th>
                                        <th>Amount</th>
                                        <th>Reviewed at</th>

                                    </tr>

                                </thead>

                                <tbody>

                                    {history.map(item => (

                                        <tr key={item.approval_id}>

                                            <td>
                                                #{item.approval_id}
                                            </td>

                                            <td>
                                                #{item.order_id}
                                            </td>

                                            <td>
                                                {item.reviewer_id ?? "—"}
                                            </td>

                                            <td>

                                                <span
                                                    className={`decision-badge ${item.status}`}
                                                >

                                                    {item.status === "approved"
                                                        ? <CheckCircle size={13} />
                                                        : <XCircle size={13} />
                                                    }

                                                    {item.status}

                                                </span>

                                            </td>

                                            <td>

                                                <span
                                                    className={`refund-state ${
                                                        item.refund_status ??
                                                        "unknown"
                                                    }`}
                                                >

                                                    {item.status === "rejected"
                                                        ? "Not executed"
                                                        : item.refund_status ??
                                                          "Not confirmed"
                                                    }

                                                </span>

                                            </td>

                                            <td>

                                                {formatAmount(
                                                    item.refund_amount
                                                )}

                                            </td>

                                            <td className="history-date">

                                                {formatDate(
                                                    item.reviewed_at
                                                )}

                                            </td>

                                        </tr>

                                    ))}

                                </tbody>

                            </table>

                        </div>


                        {/* PAGINATION */}

                        <div className="history-pagination">

                            <span>

                                Showing{" "}

                                {historyPage * PAGE_SIZE + 1}

                                {" – "}

                                {Math.min(
                                    (historyPage + 1) * PAGE_SIZE,
                                    historyTotal
                                )}

                                {" of "}

                                {historyTotal}

                            </span>

                            <div className="pagination-controls">

                                <button
                                    className="pagination-button"
                                    disabled={
                                        historyPage === 0 ||
                                        historyLoading
                                    }
                                    onClick={() =>
                                        setHistoryPage(
                                            previous => previous - 1
                                        )
                                    }
                                    aria-label="Previous page"
                                >

                                    <ChevronLeft size={17} />

                                </button>

                                <span>

                                    {historyPage + 1} / {totalPages}

                                </span>

                                <button
                                    className="pagination-button"
                                    disabled={
                                        historyPage + 1 >= totalPages ||
                                        historyLoading
                                    }
                                    onClick={() =>
                                        setHistoryPage(
                                            previous => previous + 1
                                        )
                                    }
                                    aria-label="Next page"
                                >

                                    <ChevronRight size={17} />

                                </button>

                            </div>

                        </div>

                    </>

                )}

            </section>


            {/* RECOVERY SECTION */}

            <section className="admin-section">

                <div className="section-header">

                    <h2>Refund Recovery</h2>

                    <RotateCcw size={22} />

                </div>

                <p>
                    Check interrupted refund transactions
                    and reconcile them with the simulated
                    payment provider.
                </p>

                <button
                    className="recovery-button"
                    onClick={handleRecovery}
                    disabled={busy}
                >

                    {recovering
                        ? <LoaderCircle
                            size={18}
                            className="spinner"
                          />
                        : <RotateCcw size={18} />
                    }

                    {recovering
                        ? "Recovering refunds..."
                        : "Run Recovery"}

                </button>


                {recoveryResult && (

                    <div className="recovery-results">

                        <div>

                            <span>Checked</span>

                            <h3>{recoveryResult.checked}</h3>

                        </div>

                        <div>

                            <span>Recovered</span>

                            <h3>{recoveryResult.recovered}</h3>

                        </div>

                        <div>

                            <span>Failed</span>

                            <h3>{recoveryResult.failed}</h3>

                        </div>

                    </div>

                )}

            </section>


            <p className="dashboard-footer">

                Durable execution · Human approval ·
                Idempotent refund recovery

            </p>

        </div>

    );

}