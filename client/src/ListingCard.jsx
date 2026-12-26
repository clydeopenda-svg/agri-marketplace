import { useState } from "react";
import { Link } from "react-router-dom";
import { createOrder, deleteProduce, updateProduce } from "./api.js";
import { cropPhoto, fallbackPhoto } from "./cropPhotos.js";
import { formatKes, formatQuantity } from "./format.js";

function BuyerControls({ item, onChanged }) {
  const [quantity, setQuantity] = useState("");
  const [status, setStatus] = useState(null);
  const [sending, setSending] = useState(false);

  const amount = parseFloat(quantity);
  const tooMuch = amount > item.quantity_available;

  const handleOrder = async (event) => {
    event.preventDefault();
    if (!amount || amount <= 0) {
      setStatus({ type: "error", message: "Enter a quantity first" });
      return;
    }
    setSending(true);
    setStatus(null);
    try {
      await createOrder([{ produce_id: item.id, quantity: amount }]);
      setQuantity("");
      setStatus({ type: "success", message: "Order placed. Follow it in My Orders." });
      onChanged();
    } catch (err) {
      setStatus({ type: "error", message: err.message || "Order failed" });
    } finally {
      setSending(false);
    }
  };

  return (
    <form onSubmit={handleOrder}>
      <div className="card-order">
        <input
          type="number"
          aria-label={`Quantity of ${item.name} in ${item.unit}`}
          placeholder={item.unit}
          value={quantity}
          onChange={(e) => setQuantity(e.target.value)}
          min="0"
          max={item.quantity_available}
          step="any"
        />
        <button type="submit" className="btn btn-primary" disabled={sending || tooMuch}>
          {sending ? "Ordering..." : amount > 0 && !tooMuch ? `Order · ${formatKes(amount * item.price_per_unit)}` : "Order"}
        </button>
      </div>
      {tooMuch && (
        <p className="order-status error">Only {formatQuantity(item.quantity_available, item.unit)} left</p>
      )}
      {status && <p className={`order-status ${status.type}`} role="status">{status.message}</p>}
    </form>
  );
}

function OwnerControls({ item, onChanged }) {
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState("");

  const run = async (action) => {
    setError("");
    try {
      await action();
      onChanged();
    } catch (err) {
      setConfirming(false);
      setError(err.message || "Something went wrong");
    }
  };

  return (
    <>
      <div className="card-order">
        {confirming ? (
          <>
            <button type="button" className="btn btn-danger" onClick={() => run(() => deleteProduce(item.id))}>
              Yes, delete
            </button>
            <button type="button" className="btn btn-secondary" onClick={() => setConfirming(false)}>Keep it</button>
          </>
        ) : (
          <>
            <Link className="btn btn-primary" to={`/edit/${item.id}`}>Edit</Link>
            {item.quantity_available > 0 && (
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => run(() => updateProduce(item.id, { quantity_available: 0 }))}
              >
                Sold out
              </button>
            )}
            <button type="button" className="btn btn-secondary" onClick={() => setConfirming(true)}>Delete</button>
          </>
        )}
      </div>
      {error && <p className="order-status error" role="alert">{error}</p>}
    </>
  );
}

export default function ListingCard({ item, user, onChanged }) {
  const soldOut = item.quantity_available <= 0;
  const isOwner = user?.role === "farmer" && user.id === item.farmer_id;

  return (
    <article className="card">
      <div className="card-photo">
        <img
          className="card-image"
          src={item.image_url || cropPhoto(item.name)}
          alt=""
          loading="lazy"
          onError={(e) => {
            if (e.target.src !== fallbackPhoto) e.target.src = fallbackPhoto;
          }}
        />
        {soldOut && <span className="card-flag">Sold out</span>}
      </div>
      <span className="card-category">{item.category}</span>
      <h3>{item.name}</h3>
      <p className="card-price">{formatKes(item.price_per_unit)} <span>per {item.unit}</span></p>
      {item.description && <p className="card-desc">{item.description}</p>}
      <p className="card-meta">
        {item.farmer?.name}
        {item.farmer?.location ? `, ${item.farmer.location}` : ""}
        {!soldOut && <> · {formatQuantity(item.quantity_available, item.unit)} left</>}
      </p>

      <div className="card-actions">
        {isOwner && <OwnerControls item={item} onChanged={onChanged} />}
        {user?.role === "buyer" && !soldOut && <BuyerControls item={item} onChanged={onChanged} />}
        {!user && !soldOut && <Link className="btn btn-secondary" to="/login">Log in to order</Link>}
      </div>
    </article>
  );
}
