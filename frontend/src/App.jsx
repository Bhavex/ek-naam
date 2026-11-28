import { useState } from "react";
import { shrinkPhoto } from "./shrink.js";
import { runCheck } from "./api.js";

const SLOTS = [
  { type: "aadhaar", label: "Aadhaar (masked)" },
  { type: "marksheet", label: "12th marksheet" },
  { type: "passbook", label: "Bank passbook" },
];

const DOCUMENT_LABELS = Object.fromEntries(SLOTS.map(({ type, label }) => [type, label]));
const IDENTITY_LABELS = {
  same_person: "Same person",
  unclear: "Needs review",
  different_person: "Different person",
};
const DOB_LABELS = {
  match: "DOB matches",
  different: "DOB differs",
  not_printed: "DOB not printed",
  unreadable: "DOB unreadable",
  missing: "DOB missing",
};
const BADGE_BASE = {
  display: "inline-block",
  borderRadius: "999px",
  padding: "0.2rem 0.65rem",
  fontSize: "0.9rem",
  fontWeight: 600,
};
const PORTAL_BADGES = {
  match: { label: "Match", color: "#166534", background: "#dcfce7" },
  will_likely_fail: { label: "Will likely fail", color: "#991b1b", background: "#fee2e2" },
  not_checked: { label: "Not checked", color: "#6b7280", background: "#f3f4f6" },
};
const IDENTITY_BADGES = {
  same_person: { color: "#166534", background: "#dcfce7" },
  unclear: { color: "#92400e", background: "#fef3c7" },
  different_person: { color: "#991b1b", background: "#fee2e2" },
};

function dobStatusLabel(row) {
  if (row.dob === "year_only") {
    const referenceYear = row.reference?.slice(0, 4);
    const valueYear = row.value?.slice(0, 4);
    if (referenceYear && referenceYear === valueYear) {
      return "Birth year agrees; full date cannot be checked";
    }
    return "Only partial DOB is available; full date cannot be checked";
  }
  return DOB_LABELS[row.dob] || "DOB status unavailable";
}

function PortalBadge({ value }) {
  const state = value === "match"
    ? PORTAL_BADGES.match
    : value === "will_likely_fail"
      ? PORTAL_BADGES.will_likely_fail
      : PORTAL_BADGES.not_checked;

  return (
    <span
      aria-label={state.label}
      style={{ ...BADGE_BASE, color: state.color, background: state.background }}
    >
      {state.label}
    </span>
  );
}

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
      {SLOTS.map((slot) => (
        <label key={slot.type}>
          {slot.label}
          <input
            type="file"
            accept="image/*"
            capture="environment"
            onChange={(e) => e.target.files[0] && pick(slot.type, e.target.files[0])}
          />
          {photos[slot.type] && <span>{Math.round(photos[slot.type].bytes / 1024)} KB ready</span>}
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
      {result && (
        <section aria-label="Comparison results">
          {result.documents
            .filter((document) => document.type !== "aadhaar")
            .map((document) => {
              const rows = result.comparisons.filter((row) => row.document === document.type);
              const identity = IDENTITY_BADGES[document.identity] || IDENTITY_BADGES.unclear;
              return (
                <article
                  key={document.type}
                  style={{
                    border: "1px solid #d1d5db",
                    borderRadius: "0.75rem",
                    marginTop: "1rem",
                    padding: "1rem",
                  }}
                >
                  <h2>{DOCUMENT_LABELS[document.type] || document.type}</h2>
                  <p>
                    Identity:{" "}
                    <span
                      style={{
                        ...BADGE_BASE,
                        color: identity.color,
                        background: identity.background,
                      }}
                    >
                      {IDENTITY_LABELS[document.identity] || IDENTITY_LABELS.unclear}
                    </span>
                  </p>
                  {rows.map((row) => (
                    <div
                      key={document.type + "-" + row.field}
                      style={{ borderTop: "1px solid #e5e7eb", paddingTop: "0.5rem" }}
                    >
                      <h3>{row.field === "dob" ? "Date of birth" : "Name"}</h3>
                      <p>
                        Portal: <PortalBadge value={row.portal} />
                      </p>
                      {row.field === "name" && row.person && <p>Name result: {row.person}</p>}
                      {row.field === "dob" && (
                        <p>{dobStatusLabel(row)}</p>
                      )}
                      <p>Reference: {row.reference || "Not available"}</p>
                      <p>{DOCUMENT_LABELS[document.type] || "Document"}: {row.value || "Not available"}</p>
                      {row.reasons?.length > 0 && (
                        <p>Reason: {row.reasons.map((reason) => reason.replaceAll("_", " ")).join(", ")}</p>
                      )}
                      {row.fix && <p>Suggested action: {row.fix.change}</p>}
                    </div>
                  ))}
                </article>
              );
            })}
        </section>
      )}
    </main>
  );
}
