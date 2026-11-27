import { useState } from "react";
import { shrinkPhoto } from "./shrink.js";
import { runCheck } from "./api.js";

const SLOTS = [
  { type: "aadhaar", label: "Aadhaar (masked)" },
  { type: "marksheet", label: "12th marksheet" },
  { type: "passbook", label: "Bank passbook" },
];

export default function App() {
  const [photos, setPhotos] = useState({});
  const [language, setLanguage] = useState("hi");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function pick(type, file) {
    setError("");
    try {
      const shrunk = await shrinkPhoto(file);
      setPhotos((p) => ({ ...p, [type]: shrunk }));
    } catch (e) {
      setError(e.message);
    }
  }

  async function check() {
    setBusy(true);
    setError("");
    try {
      const documents = Object.entries(photos).map(([type, p]) => ({ type, image: p.base64 }));
      setResult(await runCheck({ language, documents }));
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main>
      <h1>Ek Naam</h1>
      <p>Your photos are checked in memory and never stored.</p>
      {SLOTS.map((s) => (
        <label key={s.type}>
          {s.label}
          <input
            type="file"
            accept="image/*"
            capture="environment"
            onChange={(e) => e.target.files[0] && pick(s.type, e.target.files[0])}
          />
          {photos[s.type] && <span>{Math.round(photos[s.type].bytes / 1024)} KB ready</span>}
        </label>
      ))}
      <select value={language} onChange={(e) => setLanguage(e.target.value)}>
        <option value="hi">हिन्दी</option>
        <option value="en">English</option>
      </select>
      <button disabled={!photos.aadhaar || busy} onClick={check}>
        {busy ? "Checking…" : "Check my documents"}
      </button>
      {error && <p role="alert">{error}</p>}
      {result && <pre>{JSON.stringify(result.comparisons, null, 2)}</pre>}
    </main>
  );
}
