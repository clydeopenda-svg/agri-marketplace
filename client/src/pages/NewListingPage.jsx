import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { createProduce, getCurrentUser, getListing, updateProduce } from "../api.js";

// Used for both /new and /edit/:id.
export default function ListingFormPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const user = getCurrentUser();
  const [form, setForm] = useState({
    name: "",
    category: "",
    price_per_unit: "",
    unit: "kg",
    quantity_available: "",
    description: "",
    image_url: "",
  });
  const [error, setError] = useState("");
  const [ready, setReady] = useState(!id);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!id) return;
    getListing(id)
      .then((listing) => {
        setForm((empty) =>
          Object.fromEntries(Object.keys(empty).map((field) => [field, listing[field] ?? ""]))
        );
        setReady(true);
      })
      .catch((err) => setError(err.message || "Could not load this listing"));
  }, [id]);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSaving(true);
    try {
      const listing = {
        ...form,
        price_per_unit: parseFloat(form.price_per_unit),
        quantity_available: parseFloat(form.quantity_available),
      };
      await (id ? updateProduce(id, listing) : createProduce(listing));
      navigate("/");
    } catch (err) {
      setError(err.message || "Could not save the listing. Check your inputs and try again.");
    } finally {
      setSaving(false);
    }
  };

  if (!user) {
    return (
      <div className="page-narrow">
        <p>You must be logged in to post a listing.</p>
      </div>
    );
  }

  if (user.role !== "farmer") {
    return (
      <div className="page-narrow">
        <p>Only farmer accounts can post produce listings.</p>
      </div>
    );
  }

  return (
    <div className="page-narrow">
      <h1>{id ? "Edit Listing" : "Post a Produce Listing"}</h1>
      {error && <div className="alert-error" role="alert">{error}</div>}
      {ready && <form onSubmit={handleSubmit} className="form">
        <div className="field">
          <label htmlFor="name">Crop name</label>
          <input id="name" name="name" placeholder="e.g. Maize" value={form.name} onChange={handleChange} required />
        </div>
        <div className="field">
          <label htmlFor="category">Category</label>
          <input id="category" name="category" placeholder="e.g. Vegetables" list="categories" value={form.category} onChange={handleChange} required />
          <datalist id="categories">
            {["Vegetables", "Fruits", "Cereals", "Legumes", "Poultry", "Dairy"].map((name) => (
              <option key={name} value={name} />
            ))}
          </datalist>
        </div>
        <div className="field">
          <label htmlFor="quantity_available">Quantity available</label>
          <input id="quantity_available" name="quantity_available" type="number" min="0" step="any" value={form.quantity_available} onChange={handleChange} required />
        </div>
        <div className="field">
          <label htmlFor="unit">Unit</label>
          <input id="unit" name="unit" placeholder="kg, bags, crates" value={form.unit} onChange={handleChange} required />
        </div>
        <div className="field">
          <label htmlFor="price_per_unit">Price per unit (KES)</label>
          <input id="price_per_unit" name="price_per_unit" type="number" min="0.01" step="any" value={form.price_per_unit} onChange={handleChange} required />
        </div>
        <div className="field">
          <label htmlFor="image_url">Image URL (optional)</label>
          <input id="image_url" name="image_url" placeholder="https://example.com/photo.jpg" value={form.image_url} onChange={handleChange} />
        </div>
        <div className="field">
          <label htmlFor="description">Description (optional)</label>
          <textarea id="description" name="description" value={form.description} onChange={handleChange} />
        </div>
        <button type="submit" className="btn btn-primary" disabled={saving}>
          {saving ? "Saving..." : id ? "Save Changes" : "Post Listing"}
        </button>
      </form>}
    </div>
  );
}