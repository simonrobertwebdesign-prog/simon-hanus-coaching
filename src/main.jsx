import React from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import { DEMO } from "./config";
import { keepCodeFromUrl } from "./lib/gifts";
import "./styles.css";

// GitHub Pages can't send the header that stops other sites showing ours inside a frame,
// so the live site refuses to run in one (protects the log-in page from click tricks).
// The demo previews run inside Claude's frame, so they're left alone.
const framed = (() => { try { return window.top !== window.self; } catch { return true; } })();
if (!DEMO && framed) {
  try { window.top.location.replace(window.location.href); } catch { /* the other site blocked it: show nothing */ }
} else {
  keepCodeFromUrl(); // a discount code in the link (?code=...) is kept for the payment page
  createRoot(document.getElementById("root")).render(<App />);
}
