import { HashRouter, Routes, Route, Link, NavLink, useLocation, useNavigate } from "react-router-dom";
import { getCurrentUser, logout } from "./api.js";
import ListingsPage from "./pages/ListingsPage.jsx";
import ListingFormPage from "./pages/NewListingPage.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import RegisterPage from "./pages/RegisterPage.jsx";
import OrdersPage from "./pages/OrdersPage.jsx";

function Navbar() {
  // Reading the location re-renders the bar after login and logout, which
  // both navigate.
  useLocation();
  const navigate = useNavigate();
  const user = getCurrentUser();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <nav className="navbar" aria-label="Main">
      <Link to="/" className="navbar-brand">🌾 Agri Marketplace</Link>
      <div className="navbar-links">
        <NavLink to="/" end>Browse Produce</NavLink>
        {user?.role === "farmer" && <NavLink to="/new">Post a Listing</NavLink>}
        {user ? (
          <>
            <NavLink to="/orders">{user.role === "farmer" ? "My Sales" : "My Orders"}</NavLink>
            <button type="button" className="navbar-button" onClick={handleLogout}>Log Out</button>
          </>
        ) : (
          <>
            <NavLink to="/login">Log In</NavLink>
            <NavLink to="/register">Register</NavLink>
          </>
        )}
      </div>
    </nav>
  );
}

// Hash routes (/#/orders) because the static host answers 404 when someone
// refreshes or shares a path like /orders.
export default function App() {
  return (
    <HashRouter>
      <Navbar />
      <Routes>
        <Route path="/" element={<ListingsPage />} />
        <Route path="/new" element={<ListingFormPage key="new" />} />
        <Route path="/edit/:id" element={<ListingFormPage key="edit" />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/orders" element={<OrdersPage />} />
        <Route path="*" element={<ListingsPage />} />
      </Routes>
    </HashRouter>
  );
}
