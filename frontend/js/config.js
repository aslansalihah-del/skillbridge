// ============================================================
// config.js — WHERE IS THE BACKEND?
// After you deploy the backend on Render, paste its URL below
// (keep the "/api" at the end). That's the only change needed.
// ============================================================
const BACKEND_URL = "https://skillbridge-api-yqui.onrender.com/api";

const IS_LOCAL = ["localhost", "127.0.0.1"].includes(location.hostname);
const API_URL = IS_LOCAL ? "http://127.0.0.1:5000/api" : BACKEND_URL;
