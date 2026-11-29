import { useEffect, useState } from "react";
import { getPhotoDimensions, shrinkPhoto } from "./shrink.js";
import { runCheck } from "./api.js";
import "./App.css";

const MIN_AADHAAR_IMAGE_RATIO = 1.15;
const MAX_AADHAAR_IMAGE_RATIO = 2.4;

const SLOTS = [
  { type: "aadhaar", label: { en: "Aadhaar", hi: "आधार कार्ड" } },
  { type: "passbook", label: { en: "Bank passbook", hi: "बैंक पासबुक" } },
  { type: "marksheet", label: { en: "Class 12 marksheet", hi: "कक्षा 12 की मार्कशीट" } },
];

const COPY = {
  en: {
    intro: "Check that the details on your documents match before you apply.",
    privacy: "Photos are processed in memory and not stored. Only the verdict is kept for one hour.",
    optional: "Aadhaar is required. Passbook and Class 12 marksheet are optional.",
    camera: "Take photo",
    gallery: "Choose from gallery",
    remove: "Remove photo",
    check: "Check my documents",
    retry: "Try again",
    required: "Required",
    optionalBadge: "Optional",
    uploaded: "uploaded",
    uploadProgress: (count) => `${count} of 3 uploaded`,
    aadhaarHint: "Upload masked Aadhaar (only last 4 digits visible)",
    invalidAadhaarPhoto: "This doesn't look like an Aadhaar card, try again.",
    darkMode: "Dark mode",
    lightMode: "Light mode",
    checking: "Checking…",
    timeoutNote: "This can take up to 45 seconds.",
    missingAadhaar: "Please add your Aadhaar photo before checking.",
    progress: [
      "Preparing your photos…",
      "Sending them for checking…",
      "Comparing document details…",
    ],
    invalidImage: "Please choose an image file.",
    preview: "photo preview",
    language: "Language",
  },
  hi: {
    intro: "आवेदन करने से पहले अपने दस्तावेज़ों की जानकारी मिलाएँ।",
    privacy: "फ़ोटो मेमोरी में प्रोसेस होती हैं और सेव नहीं की जातीं। केवल नतीजा एक घंटे तक रखा जाता है।",
    optional: "आधार कार्ड ज़रूरी है। बैंक पासबुक और कक्षा 12 की मार्कशीट वैकल्पिक हैं।",
    camera: "फ़ोटो लें",
    gallery: "गैलरी से चुनें",
    remove: "फ़ोटो हटाएँ",
    check: "दस्तावेज़ जाँचें",
    retry: "फिर से कोशिश करें",
    required: "ज़रूरी",
    optionalBadge: "वैकल्पिक",
    uploaded: "अपलोड हुआ",
    uploadProgress: (count) => `3 में से ${count} दस्तावेज़ अपलोड`,
    aadhaarHint: "मास्क किया हुआ आधार कार्ड अपलोड करें (केवल आख़िरी 4 अंक दिखें)",
    invalidAadhaarPhoto: "यह आधार कार्ड जैसा नहीं लग रहा है, कृपया फिर से कोशिश करें।",
    darkMode: "डार्क मोड",
    lightMode: "लाइट मोड",
    checking: "जाँच हो रही है…",
    timeoutNote: "इसमें 45 सेकंड तक लग सकते हैं।",
    missingAadhaar: "जाँच से पहले आधार कार्ड की फ़ोटो जोड़ें।",
    progress: [
      "फ़ोटो तैयार की जा रही हैं…",
      "जाँच के लिए भेजी जा रही हैं…",
      "दस्तावेज़ों की जानकारी मिलाई जा रही है…",
    ],
    invalidImage: "कृपया इमेज फ़ाइल चुनें।",
    preview: "फ़ोटो का पूर्वावलोकन",
    language: "भाषा",
  },
};

export default function App() {
  const [photos, setPhotos] = useState({});
  const [language, setLanguage] = useState("hi");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [canRetryCheck, setCanRetryCheck] = useState(false);
  const [busy, setBusy] = useState(false);
  const [progressIndex, setProgressIndex] = useState(0);
  const [nightMode, setNightMode] = useState(false);
  const copy = COPY[language];
  const uploadedCount = SLOTS.filter((slot) => photos[slot.type]).length;

  useEffect(() => {
    document.documentElement.dataset.theme = nightMode ? "dark" : "light";
    return () => {
      delete document.documentElement.dataset.theme;
    };
  }, [nightMode]);

  useEffect(() => {
    if (!busy) return undefined;
    setProgressIndex(0);
    const intervalId = setInterval(() => {
      setProgressIndex((index) => (index + 1) % copy.progress.length);
    }, 5000);
    return () => clearInterval(intervalId);
  }, [busy, copy.progress.length]);

  async function pick(type, file) {
    try {
      if (type === "aadhaar") {
        const { width, height } = await getPhotoDimensions(file);
        const aspectRatio = Math.max(width, height) / Math.min(width, height);
        if (
          !Number.isFinite(aspectRatio) ||
          aspectRatio < MIN_AADHAAR_IMAGE_RATIO ||
          aspectRatio > MAX_AADHAAR_IMAGE_RATIO
        ) {
          setError(copy.invalidAadhaarPhoto);
          return;
        }
      }
      const shrunk = await shrinkPhoto(file);
      setPhotos((p) => ({ ...p, [type]: shrunk }));
    } catch (error) {
      setError(error instanceof Error ? error.message : "Could not open this photo.");
    }
  }

  function clearPhoto(type) {
    setPhotos((current) => {
      const next = { ...current };
      delete next[type];
      return next;
    });
    setResult(null);
  }

  function handleFileChange(type, event) {
    const file = event.currentTarget.files?.[0];
    event.currentTarget.value = "";
    if (!file) return;
    clearPhoto(type);
    setError("");
    setCanRetryCheck(false);
    if (!file.type.startsWith("image/")) {
      setError(copy.invalidImage);
      return;
    }
    pick(type, file);
  }

  function removePhoto(type) {
    clearPhoto(type);
    setError("");
    setCanRetryCheck(false);
  }

  async function check() {
    if (!photos.aadhaar) {
      setCanRetryCheck(false);
      setError(copy.missingAadhaar);
      return;
    }
    setBusy(true);
    setError("");
    setCanRetryCheck(false);
    setResult(null);
    try {
      const documents = Object.entries(photos).map(([type, p]) => ({ type, image: p.base64 }));
      setResult(await runCheck({ language, documents }));
      setPhotos({});
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong. Please try again.");
      setCanRetryCheck(true);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="app-shell">
      <header className="app-header">
        <div>
          <h1>Ek Naam</h1>
          <p className="intro">{copy.intro}</p>
        </div>
        <div className="header-actions">
          <label className="language-picker">
            <span>{copy.language}</span>
            <select value={language} onChange={(e) => setLanguage(e.target.value)}>
              <option value="hi">हिन्दी</option>
              <option value="en">English</option>
            </select>
          </label>
          <button
            className="theme-toggle"
            type="button"
            aria-pressed={nightMode}
            onClick={() => setNightMode((enabled) => !enabled)}
          >
            {nightMode ? copy.lightMode : copy.darkMode}
          </button>
        </div>
      </header>

      <section className="privacy-notice" aria-label="Privacy notice">
        <span className="privacy-icon" aria-hidden="true">✓</span>
        <p>{copy.privacy}</p>
      </section>

      <p className="optional-note">{copy.optional}</p>
      <p className="upload-progress" role="status" aria-live="polite">
        {copy.uploadProgress(uploadedCount)}
      </p>

      <section className="photo-grid" aria-label="Document photos">
        {SLOTS.map((slot) => {
          const photo = photos[slot.type];
          return (
            <article className="photo-card" key={slot.type}>
              <div className="card-heading">
                <h2>{slot.label[language]}</h2>
                <div className="card-status">
                  {photo && <span className="uploaded-check" role="img" aria-label={copy.uploaded}>✓</span>}
                  {slot.type === "aadhaar" ? (
                    <span className="required-badge">{copy.required}</span>
                  ) : (
                    <span className="optional-badge">{copy.optionalBadge}</span>
                  )}
                </div>
              </div>
              {photo ? (
                <div className="photo-preview">
                  <img
                    src={`data:image/jpeg;base64,${photo.base64}`}
                    alt={`${slot.label[language]} ${copy.preview}`}
                  />
                </div>
              ) : (
                <div className="empty-preview" aria-hidden="true">
                  <span>＋</span>
                </div>
              )}
              <div className="upload-actions">
                <label className="upload-button upload-button-primary">
                  <span>{copy.camera}</span>
                  <input
                    type="file"
                    accept="image/*"
                    capture="environment"
                    onChange={(event) => handleFileChange(slot.type, event)}
                  />
                </label>
                <label className="upload-button upload-button-secondary">
                  <span>{copy.gallery}</span>
                  <input
                    type="file"
                    accept="image/*"
                    onChange={(event) => handleFileChange(slot.type, event)}
                  />
                </label>
              </div>
              {slot.type === "aadhaar" && <p className="card-hint">{copy.aadhaarHint}</p>}
              {photo && (
                <button className="remove-button" type="button" onClick={() => removePhoto(slot.type)}>
                  {copy.remove}
                </button>
              )}
            </article>
          );
        })}
      </section>

      {busy && (
        <section className="checking-panel" role="status" aria-live="polite">
          <span className="spinner" aria-hidden="true" />
          <div>
            <h2>{copy.checking}</h2>
            <p>{copy.progress[progressIndex]}</p>
            <p className="checking-time-note">{copy.timeoutNote}</p>
          </div>
        </section>
      )}
      {error && <p className="error-message" role="alert">{error}</p>}
      <button className="check-button" disabled={!photos.aadhaar || busy} onClick={check}>
        {busy ? copy.checking : canRetryCheck ? copy.retry : copy.check}
      </button>
      {result && <pre className="result-debug">{JSON.stringify(result.comparisons, null, 2)}</pre>}
    </main>
  );
}
