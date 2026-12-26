import { useCallback, useEffect, useRef, useState } from "react";
import { getProduce, getCurrentUser } from "../api.js";
import { Link } from "react-router-dom";
import ListingCard from "../ListingCard.jsx";

const PAGE_SIZE = 24;

export default function ListingsPage() {
  const user = getCurrentUser();
  const listingsRef = useRef(null);
  const latestRequest = useRef(0);
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [categories, setCategories] = useState([]);
  const [searchText, setSearchText] = useState("");
  const [filters, setFilters] = useState({ q: "", category: "", sort: "newest", mine: false });
  const [loading, setLoading] = useState(true);
  const [slow, setSlow] = useState(false);
  const [error, setError] = useState("");

  const userId = user?.id;

  const fetchProduce = useCallback(
    async ({ page = 1, quiet = false } = {}) => {
      const requestId = ++latestRequest.current;
      if (!quiet) setLoading(true);
      setError("");
      try {
        const params = { sort: filters.sort, page, per_page: PAGE_SIZE };
        if (filters.q) params.q = filters.q;
        if (filters.category) params.category = filters.category;
        if (filters.mine) params.farmer_id = userId;
        const data = await getProduce(params);
        // A slower, older search must not replace a newer one.
        if (requestId !== latestRequest.current) return;
        setItems((previous) => (page === 1 ? data.items : [...previous, ...data.items]));
        setTotal(data.total);
        // Keep every category seen so far, so the chips stay put while filtering.
        setCategories((previous) =>
          [...new Set([...previous, ...data.items.map((item) => item.category).filter(Boolean)])].sort()
        );
      } catch (err) {
        if (requestId === latestRequest.current) setError(err.message || "Failed to load produce");
      } finally {
        if (requestId === latestRequest.current) setLoading(false);
      }
    },
    [filters, userId]
  );

  useEffect(() => {
    fetchProduce();
  }, [fetchProduce]);

  // The free backend sleeps when nobody uses it, so explain a long first wait.
  useEffect(() => {
    if (!loading) {
      setSlow(false);
      return undefined;
    }
    const timer = setTimeout(() => setSlow(true), 4000);
    return () => clearTimeout(timer);
  }, [loading]);

  const updateFilters = (changes) => setFilters((previous) => ({ ...previous, ...changes }));

  const handleSearch = (event) => {
    event.preventDefault();
    updateFilters({ q: searchText.trim() });
    listingsRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  const clearFilters = () => {
    setSearchText("");
    setFilters({ q: "", category: "", sort: "newest", mine: false });
  };

  const isFiltered = Boolean(filters.q || filters.category || filters.mine);

  return (
    <>
      <section className="hero">
        <video
          className="hero-video"
          autoPlay
          muted
          loop
          playsInline
          preload="auto"
          poster="/media/hero-poster.jpg"
          aria-hidden="true"
        >
          <source src="/media/hero-tall.mp4" type="video/mp4" media="(max-aspect-ratio: 3/4)" />
          <source src="/media/hero-wide.mp4" type="video/mp4" />
        </video>
        <div className="hero-overlay" />
        <div className="hero-content">
          <h1>Fresh Produce, Straight From the Farm</h1>
          <p>Buy directly from local farmers — no middlemen, fair prices.</p>
          <form className="hero-search" role="search" onSubmit={handleSearch}>
            <input
              type="search"
              aria-label="Search produce"
              placeholder="Search for tomatoes, maize, eggs..."
              value={searchText}
              onChange={(e) => setSearchText(e.target.value)}
            />
            <button type="submit" className="btn btn-primary">Search</button>
          </form>
        </div>
      </section>

      {!user && (
        <section className="how-it-works">
          <div className="how-it-works-inner">
            <h2>How Agri Marketplace Works</h2>
            <p className="how-it-works-subtitle">
              A simple, direct way for farmers and buyers to trade — no middlemen, no guesswork.
            </p>
            <div className="how-it-works-columns">
              <div>
                <p className="how-column-title">Farmers</p>
                <div className="how-step">
                  <div className="how-step-number">1</div>
                  <div className="how-step-text">
                    <h4>Create a free account</h4>
                    <p>Register as a Farmer in under a minute, no fees to join.</p>
                  </div>
                </div>
                <div className="how-step">
                  <div className="how-step-number">2</div>
                  <div className="how-step-text">
                    <h4>List your produce</h4>
                    <p>Post what you have available, crop, quantity, unit, and your price. You set the price.</p>
                  </div>
                </div>
                <div className="how-step">
                  <div className="how-step-number">3</div>
                  <div className="how-step-text">
                    <h4>Receive orders directly</h4>
                    <p>Buyers order straight from your listing. Track every order in one place.</p>
                  </div>
                </div>
                <div className="how-step">
                  <div className="how-step-number">4</div>
                  <div className="how-step-text">
                    <h4>Get paid fairly</h4>
                    <p>Reach more buyers without losing margin to intermediaries.</p>
                  </div>
                </div>
              </div>

              <div>
                <p className="how-column-title">Buyers</p>
                <div className="how-step">
                  <div className="how-step-number">1</div>
                  <div className="how-step-text">
                    <h4>Browse fresh listings</h4>
                    <p>Search produce by category and see what local farmers have available right now.</p>
                  </div>
                </div>
                <div className="how-step">
                  <div className="how-step-number">2</div>
                  <div className="how-step-text">
                    <h4>Order what you need</h4>
                    <p>Pick a quantity and place your order in a couple of clicks.</p>
                  </div>
                </div>
                <div className="how-step">
                  <div className="how-step-number">3</div>
                  <div className="how-step-text">
                    <h4>Track your orders</h4>
                    <p>Follow your order status from your own Orders page, anytime.</p>
                  </div>
                </div>
                <div className="how-step">
                  <div className="how-step-number">4</div>
                  <div className="how-step-text">
                    <h4>Support local farmers</h4>
                    <p>Every order goes directly to the farmer who grew it, fresher produce, fairer trade.</p>
                  </div>
                </div>
              </div>
            </div>

            <div className="how-it-works-cta">
              <Link to="/register" className="btn btn-primary">Get Started</Link>
            </div>
          </div>
        </section>
      )}

      <div className="page" ref={listingsRef}>
        <div className="page-header">
          <h2>{filters.mine ? "My Listings" : "Available Listings"}</h2>
          {user && <span className="user-badge">Hi, {user.name} ({user.role})</span>}
        </div>

        <div className="filter-bar">
          <div className="chips" role="group" aria-label="Filter by category">
            {["", ...categories].map((category) => (
              <button
                key={category || "all"}
                type="button"
                className="chip"
                aria-pressed={filters.category === category}
                onClick={() => updateFilters({ category })}
              >
                {category || "All"}
              </button>
            ))}
            {user?.role === "farmer" && (
              <button
                type="button"
                className="chip"
                aria-pressed={filters.mine}
                onClick={() => updateFilters({ mine: !filters.mine })}
              >
                My listings
              </button>
            )}
          </div>
          <label className="sort">
            Sort by
            <select value={filters.sort} onChange={(e) => updateFilters({ sort: e.target.value })}>
              <option value="newest">Newest</option>
              <option value="price_low">Price: low to high</option>
              <option value="price_high">Price: high to low</option>
            </select>
          </label>
        </div>

        {error && (
          <div className="alert-error" role="alert">
            {error}{" "}
            <button type="button" className="link-button" onClick={() => fetchProduce()}>Try again</button>
          </div>
        )}

        {slow && <p className="slow-note" role="status">Waking up the server. The first visit can take up to a minute.</p>}

        {loading && items.length === 0 ? (
          <div className="card-grid" aria-hidden="true">
            {[1, 2, 3, 4].map((n) => <div key={n} className="card card-skeleton" />)}
          </div>
        ) : !error && items.length === 0 ? (
          <div className="empty-state">
            <p>{isFiltered ? "Nothing matches that yet." : "No produce has been listed yet."}</p>
            {isFiltered && (
              <button type="button" className="btn btn-secondary" onClick={clearFilters}>Show all produce</button>
            )}
          </div>
        ) : (
          <>
            <div className="card-grid" aria-busy={loading}>
              {items.map((item) => (
                <ListingCard key={item.id} item={item} user={user} onChanged={() => fetchProduce({ quiet: true })} />
              ))}
            </div>
            {items.length < total && (
              <div className="load-more">
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={loading}
                  onClick={() => fetchProduce({ page: Math.floor(items.length / PAGE_SIZE) + 1, quiet: true })}
                >
                  Show more
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </>
  );
}
