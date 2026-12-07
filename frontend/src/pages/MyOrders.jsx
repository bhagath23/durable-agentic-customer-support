import { useEffect, useState } from "react";

import {
    Package,
    Truck,
    CheckCircle,
    MessageCircle,
    RefreshCw,
    LoaderCircle,
    AlertCircle,
    CreditCard
} from "lucide-react";

import { getCustomerOrders } from "../services/api";

import "./MyOrders.css";


const formatAmount = (amount) => {

    return Number(amount).toLocaleString("en-IN", {
        style: "currency",
        currency: "INR"
    });

};


const formatDate = (date) => {

    if (!date) return "Unavailable";

    return new Date(date).toLocaleDateString("en-IN", {
        day: "numeric",
        month: "short",
        year: "numeric"
    });

};


const formatStatus = (status) => {

    if (!status) return "Unknown";

    return status.replaceAll("_", " ");

};


export default function MyOrders({
    customer,
    onOrderSupport,
    onGeneralSupport
}) {

    const [orders, setOrders] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");


    const fetchOrders = async () => {

        setLoading(true);
        setError("");

        try {

            const result = await getCustomerOrders();

            setOrders(result.orders || []);

        } catch (err) {

            setError("Unable to load your orders. Please try again.");

        } finally {

            setLoading(false);

        }

    };


    useEffect(() => {

        fetchOrders();

    }, []);


    const deliveredOrders = orders.filter(
        order => order.shipping_status === "delivered"
    ).length;


    const activeOrders = orders.filter(
        order =>
            order.shipping_status !== "delivered" &&
            !["cancelled", "canceled", "refunded"].includes(
                order.order_status
            )
    ).length;


    return (

        <div className="my-orders-page">

            <header className="orders-page-header">

                <div>

                    <span className="orders-eyebrow">
                        CUSTOMER DASHBOARD
                    </span>

                    <h1>
                        Welcome back, {customer?.name?.split(" ")[0] || "Customer"}!
                    </h1>

                    <p>
                        Manage your orders and get personalized support.
                    </p>

                </div>

                <button
                    className="general-support-button"
                    onClick={onGeneralSupport}
                >

                    <MessageCircle size={18} />
                    Chat with Support

                </button>

            </header>


            {/* ORDER STATISTICS */}

            <div className="orders-stats">

                <div className="orders-stat-card">

                    <Package size={23} />

                    <div>
                        <span>Total orders</span>
                        <h2>{loading || error ? "—" : orders.length}</h2>
                    </div>

                </div>

                <div className="orders-stat-card">

                    <CheckCircle size={23} />

                    <div>
                        <span>Delivered</span>
                        <h2>{loading || error ? "—" : deliveredOrders}</h2>
                    </div>

                </div>

                <div className="orders-stat-card">

                    <Truck size={23} />

                    <div>
                        <span>In progress</span>
                        <h2>{loading || error ? "—" : activeOrders}</h2>
                    </div>

                </div>

            </div>


            {/* ORDER LIST */}

            <section className="orders-section">

                <div className="orders-section-header">

                    <div>

                        <h2>My Orders</h2>

                        <p>
                            Select an order to view its details
                            or request assistance.
                        </p>

                    </div>

                    <button
                        className="orders-refresh-button"
                        onClick={fetchOrders}
                        disabled={loading}
                        aria-label="Refresh orders"
                    >

                        <RefreshCw size={17} />
                        Refresh

                    </button>

                </div>


                {loading ? (

                    <div className="orders-empty-state">

                        <LoaderCircle
                            size={30}
                            className="orders-spinner"
                        />

                        <p>Loading your orders...</p>

                    </div>

                ) : error ? (

                    <div className="orders-empty-state">

                        <AlertCircle size={30} />

                        <p>{error}</p>

                        <button
                            className="orders-refresh-button"
                            onClick={fetchOrders}
                        >
                            Try again
                        </button>

                    </div>

                ) : orders.length === 0 ? (

                    <div className="orders-empty-state">

                        <Package size={35} />

                        <h3>No orders found</h3>

                        <p>
                            Your orders will appear here.
                        </p>

                    </div>

                ) : (

                    <div className="customer-orders-list">

                        {orders.map(order => (

                            <article
                                className="customer-order-card"
                                key={order.order_id}
                            >

                                <div className="customer-order-header">

                                    <div className="customer-order-title">

                                        <div className="customer-order-icon">
                                            <Package size={23} />
                                        </div>

                                        <div>

                                            <h3>
                                                Order #{order.order_id}
                                            </h3>

                                            <span>
                                                Placed on {formatDate(order.created_at)}
                                            </span>

                                        </div>

                                    </div>

                                    <strong className="customer-order-amount">

                                        {formatAmount(order.amount)}

                                    </strong>

                                </div>


                                <div className="customer-order-details">

                                    <div className="customer-order-detail">

                                        <Package size={17} />

                                        <div>

                                            <span>Order status</span>

                                            <strong>
                                                {formatStatus(order.order_status)}
                                            </strong>

                                        </div>

                                    </div>


                                    <div className="customer-order-detail">

                                        <CreditCard size={17} />

                                        <div>

                                            <span>Payment status</span>

                                            <strong>
                                                {formatStatus(order.payment_status)}
                                            </strong>

                                        </div>

                                    </div>


                                    <div className="customer-order-detail">

                                        <Truck size={17} />

                                        <div>

                                            <span>Shipping status</span>

                                            <strong>
                                                {formatStatus(order.shipping_status)}
                                            </strong>

                                        </div>

                                    </div>

                                </div>


                                <div className="customer-order-footer">

                                    <span>
                                        Need help with this order?
                                    </span>

                                    <button
                                        className="order-support-button"
                                        onClick={() => onOrderSupport(order)}
                                    >

                                        <MessageCircle size={17} />

                                        Get Support

                                    </button>

                                </div>

                            </article>

                        ))}

                    </div>

                )}

            </section>

        </div>

    );

}