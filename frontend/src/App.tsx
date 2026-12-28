import { useEffect, useState } from "react";

type BackendStatus = "loading" | "ok" | "error";

const messages: Record<BackendStatus, string> = {
  loading: "Asking the backend…",
  ok: "Backend answers",
  error: "Backend cannot be reached",
};

async function askBackend(): Promise<BackendStatus> {
  try {
    const response = await fetch("/api/health");
    return response.ok ? "ok" : "error";
  } catch {
    return "error";
  }
}

export default function App() {
  const [status, setStatus] = useState<BackendStatus>("loading");

  useEffect(() => {
    askBackend().then(setStatus);
  }, []);

  return (
    <main className="mx-auto max-w-xl p-8">
      <h1 className="text-3xl font-bold">JuniCV</h1>
      <p role="status" className="mt-4">
        {messages[status]}
      </p>
    </main>
  );
}
