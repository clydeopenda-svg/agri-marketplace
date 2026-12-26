// The backend serves every route under /api. Accept VITE_API_URL with or
// without the /api suffix (and with or without a trailing slash) so a
// mis-typed env var on the host can't break every request.
const RAW_API_URL = (import.meta.env.VITE_API_URL || "http://localhost:5000/api").replace(/\/+$/, "");
const BASE_URL = RAW_API_URL.endsWith("/api") ? RAW_API_URL : `${RAW_API_URL}/api`;

function getTokens() {
  return {
    access: localStorage.getItem("access_token"),
    refresh: localStorage.getItem("refresh_token"),
  };
}

function setTokens(access, refresh) {
  localStorage.setItem("access_token", access);
  if (refresh) localStorage.setItem("refresh_token", refresh);
}

export function clearTokens() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
}

export function getCurrentUser() {
  const raw = localStorage.getItem("user");
  return raw ? JSON.parse(raw) : null;
}

function setCurrentUser(user) {
  localStorage.setItem("user", JSON.stringify(user));
}

async function refreshAccessToken() {
  const { refresh } = getTokens();
  if (!refresh) return null;

  const res = await fetch(`${BASE_URL}/refresh`, {
    method: "POST",
    headers: { Authorization: `Bearer ${refresh}` },
  });
  if (!res.ok) {
    // The session is over: forget the user too, so the page doesn't keep
    // showing them as logged in.
    logout();
    return null;
  }
  const data = await res.json();
  setTokens(data.access_token, null);
  return data.access_token;
}

async function request(path, options = {}, retry = true) {
  const { access } = getTokens();
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (access) headers.Authorization = `Bearer ${access}`;

  const res = await fetch(`${BASE_URL}${path}`, { ...options, headers });

  if (res.status === 401 && retry) {
    const newAccess = await refreshAccessToken();
    if (newAccess) {
      return request(path, options, false);
    }
  }

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.error || `Request failed: ${res.status}`);
  }

  return res.json();
}

// --- Auth ---
export async function register({ name, email, password, role }) {
  const data = await request("/register", {
    method: "POST",
    body: JSON.stringify({ name, email, password, role }),
  });
  setTokens(data.access_token, data.refresh_token);
  setCurrentUser(data.user);
  return data;
}

export async function login({ email, password }) {
  const data = await request("/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
  setTokens(data.access_token, data.refresh_token);
  setCurrentUser(data.user);
  return data;
}

export function logout() {
  clearTokens();
  localStorage.removeItem("user");
}

// --- Produce ---
export async function getProduce(filters = {}) {
  const params = new URLSearchParams(filters).toString();
  return request(`/produce${params ? `?${params}` : ""}`);
}

export async function createProduce(produce) {
  return request("/produce", {
    method: "POST",
    body: JSON.stringify(produce),
  });
}

export async function getListing(id) {
  return request(`/produce/${id}`);
}

export async function updateProduce(id, changes) {
  return request(`/produce/${id}`, {
    method: "PUT",
    body: JSON.stringify(changes),
  });
}

export async function deleteProduce(id) {
  return request(`/produce/${id}`, { method: "DELETE" });
}

// --- Orders ---
export async function getOrders() {
  return request("/orders");
}

export async function createOrder(items) {
  return request("/orders", {
    method: "POST",
    body: JSON.stringify({ items }),
  });
}

export async function updateOrderStatus(orderId, status) {
  return request(`/orders/${orderId}`, {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });
}
