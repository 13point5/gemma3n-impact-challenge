import React from "react";
import { createRoot } from "react-dom/client";
import { RouterProvider } from "@tanstack/react-router";
import { QueryClientProvider } from "@tanstack/react-query";
import { router } from "./routes/router";
import { queryClient } from "./api/query-client";

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <div className="h-screen bg-white text-black">
        <div className="h-full">
          <RouterProvider router={router} />
        </div>
      </div>
    </QueryClientProvider>
  );
}

const root = createRoot(document.getElementById("app")!);
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
