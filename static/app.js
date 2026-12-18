// Shared helpers used by every page.
const API = "/api/auth";
const PAGES = { hr: "/hr.html", candidate: "/candidate.html" };

function getToken() { return localStorage.getItem("token"); }
function logout() { localStorage.removeItem("token"); window.location.href = "/"; }

// Calls the API and throws an Error with a readable message if it fails.
async function request(path, options = {}) {
  const headers = { "Content-Type": "application/json" };
  if (getToken()) headers["Authorization"] = "Bearer " + getToken();

  const response = await fetch(API + path, { ...options, headers });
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

const getMe = () => request("/me");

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

// Fills the top bar (name + logout) on dashboard pages.
function showUser(user) {
  document.getElementById("userName").textContent = user.full_name;
  document.getElementById("welcome").textContent = "Welcome, " + user.full_name + "!";
}
