import { useEffect, useRef, useState } from "react";
import { getPhotoDimensions, shrinkPhoto } from "./shrink.js";
import { cancelCurrentCheck, runCheck } from "./api.js";
import { STRINGS } from "./strings.js";
import "./App.css";

const MIN_AADHAAR_IMAGE_RATIO = 1.15;
const MAX_AADHAAR_IMAGE_RATIO = 2.4;

const SLOTS = [
  { type: "aadhaar", label: { en: "Aadhaar", hi: "आधार कार्ड" } },
  { type: "passbook", label: { en: "Bank passbook", hi: "बैंक पासबुक" } },
  { type: "marksheet", label: { en: "Class 12 marksheet", hi: "कक्षा 12 की मार्कशीट" } },
];

const ERROR_STRING_KEYS = {
  TIMEOUT: "timeout",
  NETWORK_ERROR: "network",
  HTTP_400: "badRequest",
  HTTP_413: "tooLarge",
  HTTP_502: "serviceUnavailable",
  UNREADABLE_RESPONSE: "unreadableResponse",
};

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
    backToPhotos: "Back to photos",
    cancel: "Cancel",
    startOver: "Start over",
    checkingTitle: "Checking your documents",
    checkingSteps: [
      "Reading your documents",
      "Comparing names",
      "Comparing dates of birth",
    ],
    errorTitle: "We couldn't check your documents",
    resultsTitle: "Results",
    required: "Required",
    optionalBadge: "Optional",
    uploaded: "uploaded",
    uploadProgress: (count) => `${count} of 3 uploaded`,
    aadhaarHint: "Upload masked Aadhaar (only last 4 digits visible)",
    invalidAadhaarPhoto: "This doesn't look like an Aadhaar card, try again.",
    darkMode: "Dark mode",
    lightMode: "Light mode",
    timeoutNote: "This can take up to 45 seconds.",
    missingAadhaar: "Please add your Aadhaar photo before checking.",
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
    backToPhotos: "फ़ोटो पर वापस जाएँ",
    cancel: "रद्द करें",
    startOver: "फिर से शुरू करें",
    checkingTitle: "आपके दस्तावेज़ जाँचे जा रहे हैं",
    checkingSteps: [
      "आपके दस्तावेज़ पढ़े जा रहे हैं",
      "नामों की तुलना हो रही है",
      "जन्मतिथियों की तुलना हो रही है",
    ],
    errorTitle: "आपके दस्तावेज़ों की जाँच नहीं हो सकी",
    resultsTitle: "नतीजे",
    required: "ज़रूरी",
    optionalBadge: "वैकल्पिक",
    uploaded: "अपलोड हुआ",
    uploadProgress: (count) => `3 में से ${count} दस्तावेज़ अपलोड`,
    aadhaarHint: "मास्क किया हुआ आधार कार्ड अपलोड करें (केवल आख़िरी 4 अंक दिखें)",
    invalidAadhaarPhoto: "यह आधार कार्ड जैसा नहीं लग रहा है, कृपया फिर से कोशिश करें।",
    darkMode: "डार्क मोड",
    lightMode: "लाइट मोड",
    timeoutNote: "इसमें 45 सेकंड तक लग सकते हैं।",
    missingAadhaar: "जाँच से पहले आधार कार्ड की फ़ोटो जोड़ें।",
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
  const [checkErrorKey, setCheckErrorKey] = useState(null);
  const [screen, setScreen] = useState("photos");
  const [progressIndex, setProgressIndex] = useState(0);
  const [nightMode, setNightMode] = useState(false);
  const requestIdRef = useRef(0);
  const requestInFlightRef = useRef(false);
  const copy = COPY[language];
  const uploadedCount = SLOTS.filter((slot) => photos[slot.type]).length;

  useEffect(() => {
    document.documentElement.dataset.theme = nightMode ? "dark" : "light";
    return () => {
      delete document.documentElement.dataset.theme;
    };
  }, [nightMode]);

  useEffect(() => {
    if (screen !== "checking") return undefined;
    setProgressIndex(0);
    const intervalId = setInterval(() => {
      setProgressIndex((index) => (index + 1) % copy.checkingSteps.length);
    }, 5000);
    return () => clearInterval(intervalId);
  }, [screen, copy.checkingSteps.length]);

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
    setCheckErrorKey(null);
    if (!file.type.startsWith("image/")) {
      setError(copy.invalidImage);
      return;
    }
    pick(type, file);
  }

  function removePhoto(type) {
    clearPhoto(type);
    setError("");
    setCheckErrorKey(null);
  }

  async function check() {
    if (requestInFlightRef.current) return;
    if (!photos.aadhaar) {
      setError(copy.missingAadhaar);
      return;
    }
    requestInFlightRef.current = true;
    const requestId = ++requestIdRef.current;
    setScreen("checking");
    setError("");
    setCheckErrorKey(null);
    setResult(null);
    try {
      const documents = Object.entries(photos).map(([type, p]) => ({ type, image: p.base64 }));
      const response = await runCheck({ language, documents });
      if (requestId !== requestIdRef.current) return;
      setResult(response);
      setScreen("results");
    } catch (checkError) {
      if (requestId !== requestIdRef.current || checkError?.code === "CANCELLED") return;
      setCheckErrorKey(ERROR_STRING_KEYS[checkError?.code] || "generic");
      setScreen("error");
    } finally {
      if (requestId === requestIdRef.current) requestInFlightRef.current = false;
    }
  }

  function cancelCheck() {
    requestIdRef.current += 1;
    requestInFlightRef.current = false;
    cancelCurrentCheck();
    setError("");
    setCheckErrorKey(null);
    setScreen("photos");
  }

  function backToPhotos() {
    setError("");
    setCheckErrorKey(null);
    setScreen("photos");
  }

  function startOver() {
    setPhotos({});
    setResult(null);
    setError("");
    setCheckErrorKey(null);
    setScreen("photos");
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

      {screen === "photos" && (
        <>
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

          {error && <p className="error-message" role="alert">{error}</p>}
          <button className="check-button" disabled={!photos.aadhaar} onClick={check}>
            {copy.check}
          </button>
        </>
      )}

      {screen === "checking" && (
        <section className="checking-screen">
          <div className="checking-panel" role="status" aria-live="polite">
            <span className="spinner" aria-hidden="true" />
            <div className="checking-content">
              <h2>{copy.checkingTitle}</h2>
              <ol className="checking-status-list">
                {copy.checkingSteps.map((step, index) => (
                  <li
                    className={index === progressIndex ? "checking-status-current" : ""}
                    aria-current={index === progressIndex ? "step" : undefined}
                    key={step}
                  >
                    <span className="checking-status-dot" aria-hidden="true" />
                    <span>{step}</span>
                  </li>
                ))}
              </ol>
              <p className="checking-time-note">{copy.timeoutNote}</p>
            </div>
          </div>
          <button className="secondary-action" type="button" onClick={cancelCheck}>
            {copy.cancel}
          </button>
        </section>
      )}

      {screen === "error" && (
        <section className="error-screen" role="alert">
          <h2>{copy.errorTitle}</h2>
          <p>{STRINGS[language].errors[checkErrorKey] || STRINGS[language].errors.generic}</p>
          <div className="screen-actions">
            <button className="check-button" type="button" onClick={check}>
              {copy.retry}
            </button>
            <button className="secondary-action" type="button" onClick={backToPhotos}>
              {copy.backToPhotos}
            </button>
          </div>
        </section>
      )}

      {screen === "results" && (
        <section className="results-screen">
          <h2>{copy.resultsTitle}</h2>
          <pre className="result-debug">{JSON.stringify(result?.comparisons || [], null, 2)}</pre>
          <button className="check-button" type="button" onClick={startOver}>
            {copy.startOver}
          </button>
        </section>
      )}
    </main>
  );
}
