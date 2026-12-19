// Shared helpers used by every page.
const PAGES = { hr: "/hr.html", candidate: "/candidate.html" };

function getToken() { return localStorage.getItem("token"); }
function logout() { localStorage.removeItem("token"); window.location.href = "/"; }

// Calls the API (path like "/auth/login") and throws an Error with a readable message on failure.
async function request(path, options = {}) {
  const headers = { "Content-Type": "application/json" };
  if (getToken()) headers["Authorization"] = "Bearer " + getToken();

  const response = await fetch("/api" + path, { ...options, headers });
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    // FastAPI returns a string for normal errors and a list for validation errors.
    const detail = Array.isArray(data.detail)
      ? data.detail.map((e) => e.msg.replace("Value error, ", "")).join(" ")
      : data.detail;
    throw new Error(detail || "Something went wrong.");
  }
  return data;
}

const getMe = () => request("/auth/me");

// Dashboard pages call this: returns the user, or sends them away if not allowed.
async function requireRole(role) {
  if (!getToken()) { window.location.href = "/"; return null; }
  try {
    const user = await getMe();
    if (user.role.name !== role) { window.location.href = PAGES[user.role.name]; return null; }
    return user;
  } catch {
    logout();
    return null;
  }
}

// Fills the top bar (name) and the welcome heading on dashboard pages.
function showUser(user) {
  document.getElementById("userName").textContent = user.full_name;
  document.getElementById("welcome").textContent = "Welcome, " + user.full_name + "!";
}

// ---------- Small display helpers ----------
function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text ?? "";
  return div.innerHTML.replace(/"/g, "&quot;");
}

function statusBadge(status) {
  return `<span class="status ${status}">${status}</span>`;
}

function formatDateTime(iso) {
  return iso ? new Date(iso).toLocaleString() : "-";
}

function linkTag(url, text) {
  return `<a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer">${text}</a>`;
}

function setMessage(element, text, type) {
  element.textContent = text;
  element.className = "message " + (type || "");
}
