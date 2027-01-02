import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./index.css";

// Application shell, routing, and pages will be implemented in issue #12.
createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <main className="p-8 font-sans">
      <h1 className="text-2xl font-semibold">Influencer Budget Copilot</h1>
      <p className="mt-2 text-sm text-slate-600">
        React + Vite + TypeScript scaffold ready. UI implementation tracked in GitHub issues.
      </p>
    </main>
  </StrictMode>
);
