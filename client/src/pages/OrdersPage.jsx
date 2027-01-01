import { useEffect, useState } from "react";
import { getOrders, getCurrentUser, updateOrderStatus } from "../api.js";
import { Link } from "react-router-dom";
import { formatKes, formatQuantity } from "../format.js";

const FARMER_ACTIONS = {
  pending: ["confirmed", "cancelled"],
  confirmed: ["delivered", "cancelled"],
};

export default function OrdersPage() {
  const user = getCurrentUser();
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionStatus, setActionStatus] = useState({});

  const fetchOrders = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await getOrders();
      setOrders(data.items || data);
    } catch (err) {
      setError(err.message || "Failed to load orders");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOrders();
  }, []);

  const handleStatusChange = async (orderId, newStatus) => {
    setActionStatus({ ...actionStatus, [orderId]: "updating" });
    try {
      await updateOrderStatus(orderId, newStatus);
      await fetchOrders();
      setActionStatus({ ...actionStatus, [orderId]: undefined });
    } catch (err) {
      setActionStatus({ ...actionStatus, [orderId]: err.message || "Update failed" });
    }
  };

  if (!user) {
    return (
      <div className="page">
        <p>You must be logged in to view your orders. <Link to="/login">Log in</Link></p>
      </div>
    );
  }

  return (
    <div className="page">
      <div className="page-header">
        <h1>{user.role === "farmer" ? "My Sales" : "My Orders"}</h1>
        <Link to="/" className="btn btn-secondary">Back to Browse</Link>
      </div>

      {error && <div className="alert-error" role="alert">{error}</div>}

      {loading ? (
        <p>Loading...</p>
      ) : orders.length === 0 ? (
        <p className="empty-state">
          {user.role === "farmer" ? "No sales yet." : "No orders yet."}
        </p>
      ) : (
        <div>
          {orders.map((order) => (
            <div key={order.id} className="order-card">
              <div className="order-card-header">
                <span>
                  Order #{order.id}
                  <span className="order-date"> · {new Date(order.created_at).toLocaleDateString("en-KE", { day: "numeric", month: "short", year: "numeric" })}</span>
                </span>
                <span className={`order-status-badge ${order.status}`}>{order.status}</span>
              </div>
              {(order.items || []).map((item) => (
                <div key={item.id} className="order-item-row">
                  <span>{item.produce_name}, {formatQuantity(item.quantity, item.unit)} at {formatKes(item.price_at_purchase)}</span>
                  <span>{formatKes(item.quantity * item.price_at_purchase)}</span>
                </div>
              ))}
              {order.total_amount != null && (
                <p className="order-total">Total: {formatKes(order.total_amount)}</p>
              )}

              {user.role === "farmer" && order.buyer && (
                <p className="order-contact">
                  Buyer: {order.buyer.name}, <a href={`mailto:${order.buyer.email}`}>{order.buyer.email}</a>
                  {order.buyer.phone && <>, <a href={`tel:${order.buyer.phone}`}>{order.buyer.phone}</a></>}
                </p>
              )}

              {user.role === "farmer" && FARMER_ACTIONS[order.status] && (
                <div className="card-order" style={{ marginTop: "0.75rem" }}>
                  {FARMER_ACTIONS[order.status].map((action) => (
                    <button
                      key={action}
                      className={action === "cancelled" ? "btn btn-secondary" : "btn btn-primary"}
                      disabled={actionStatus[order.id] === "updating"}
                      onClick={() => handleStatusChange(order.id, action)}
                    >
                      {action === "confirmed" ? "Confirm" : action === "delivered" ? "Mark Delivered" : "Cancel"}
                    </button>
                  ))}
                </div>
              )}

              {user.role === "buyer" && order.status === "pending" && (
                <div className="card-order" style={{ marginTop: "0.75rem" }}>
                  <button className="btn btn-secondary" disabled={actionStatus[order.id] === "updating"} onClick={() => handleStatusChange(order.id, "cancelled")}>
                    Cancel Order
                  </button>
                </div>
              )}

              {actionStatus[order.id] && actionStatus[order.id] !== "updating" && (
                <p className="order-status error" role="alert">{actionStatus[order.id]}</p>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}