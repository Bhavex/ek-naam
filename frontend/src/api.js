export async function runCheck({ language, documents }) {
  const response = await fetch(import.meta.env.VITE_API_URL, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ scheme: "pm-usp-csss", language, documents }),
  });
  const body = await response.json();
  if (!response.ok) {
    throw new Error(body.message || "Something went wrong. Please try again.");
  }
  return body;
}
