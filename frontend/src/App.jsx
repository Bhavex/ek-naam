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
    intro: "Will your scholarship form get rejected over a spelling? Check the name and date of birth on your Aadhaar, marksheet and bank passbook before you apply.",
    privacy: "Photos are not stored. Your result is kept for one hour.",
    optional: "Add your Aadhaar and at least one more document: bank passbook or Class 12 marksheet.",
    camera: "Take photo",
    gallery: "Choose from gallery",
    remove: "Remove photo",
    check: "Check my documents",
    checkTime: "Takes about 15 seconds.",
    startOverConfirm: "Start over? Your current result will be cleared from this screen.",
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
    resultsPrivacy: "Photos are not stored. Your result is kept for one hour.",
    attentionSummary: (attention, total) =>
      `The portal marks ${attention} of ${total} checks as likely to fail.`,
    attentionNote: "Counted from checks the portal marks as likely to fail.",
    documentDetails: "Extracted details",
    comparisons: "Comparisons",
    name: "Name",
    dob: "Date of birth",
    nameComparison: "Name comparison",
    dobComparison: "Date of birth comparison",
    otherComparison: "Comparison",
    documents: {
      aadhaar: "Aadhaar",
      marksheet: "Class 12 marksheet",
      passbook: "Bank passbook",
      unknown: "Document",
    },
    notAvailable: "Not available",
    pleaseCheck: "Please check this",
    typedByYou: "Typed by you",
    unknown: "Unknown",
    portalCheck: "Portal check",
    samePerson: "Same person?",
    portalMatch: "Match",
    portalLikelyFail: "Likely to fail",
    notChecked: "Not checked",
    personSame: "Same person",
    personUnclear: "Unclear",
    personDifferent: "Different person",
    dobMatch: "Date matches",
    dobDifferent: "Date differs",
    dobYearOnly: "Only the year is printed; the full date can't be checked",
    dobUnreadable: "DOB couldn't be read; check it manually",
    dobMissing: "DOB couldn't be read; check it manually",
    dobNotPrinted: "DOB isn't printed on this document",
    reasons: "Reasons",
    whatToDo: "What to do",
    documentToCorrect: "What to do",
    fixSource: "Source",
    officialGuidance: "Official guidance",
    suggestion: "Suggestion",
    guidanceUnknown: "Guidance type unavailable",
    explanation: "Explanation",
    explanationLanguageNote: (languageName) =>
      `This explanation is in ${languageName}, the language used for this check.`,
    languageNames: { en: "English", hi: "Hindi" },
    checkAgainIn: (languageName) => `Check again in ${languageName}`,
    readAloud: "Read aloud",
    pause: "Pause",
    resume: "Resume",
    stop: "Stop",
    audioUnavailable: "Audio isn't available in this language on your phone",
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
    intro: "क्या एक स्पेलिंग की वजह से आपका स्कॉलरशिप फ़ॉर्म रिजेक्ट होगा? आवेदन से पहले अपने आधार, मार्कशीट और बैंक पासबुक पर नाम और जन्मतिथि मिलाएँ।",
    privacy: "फ़ोटो सेव नहीं की जातीं। आपका नतीजा एक घंटे तक रखा जाता है।",
    optional: "आधार कार्ड और कम से कम एक और दस्तावेज़ जोड़ें: बैंक पासबुक या कक्षा 12 की मार्कशीट।",
    camera: "फ़ोटो लें",
    gallery: "गैलरी से चुनें",
    remove: "फ़ोटो हटाएँ",
    check: "दस्तावेज़ जाँचें",
    checkTime: "लगभग 15 सेकंड लगते हैं।",
    startOverConfirm: "फिर से शुरू करें? आपका मौजूदा नतीजा इस स्क्रीन से हट जाएगा।",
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
    resultsPrivacy: "फ़ोटो सेव नहीं की जातीं। आपका नतीजा एक घंटे तक रखा जाता है।",
    attentionSummary: (attention, total) =>
      `पोर्टल ने ${total} में से ${attention} जाँचों को असफल होने की आशंका वाला बताया है।`,
    attentionNote: "यह गिनती पोर्टल की असफलता की आशंका वाली जाँचों पर आधारित है।",
    documentDetails: "दस्तावेज़ों से पढ़ी गई जानकारी",
    comparisons: "तुलनाएँ",
    name: "नाम",
    dob: "जन्मतिथि",
    nameComparison: "नाम की तुलना",
    dobComparison: "जन्मतिथि की तुलना",
    otherComparison: "तुलना",
    documents: {
      aadhaar: "आधार कार्ड",
      marksheet: "कक्षा 12 की मार्कशीट",
      passbook: "बैंक पासबुक",
      unknown: "दस्तावेज़",
    },
    notAvailable: "उपलब्ध नहीं",
    pleaseCheck: "कृपया इसे जाँचें",
    typedByYou: "आपने टाइप किया",
    unknown: "अज्ञात",
    portalCheck: "पोर्टल की जाँच",
    samePerson: "क्या एक ही व्यक्ति हैं?",
    portalMatch: "मेल है",
    portalLikelyFail: "असफल होने की आशंका",
    notChecked: "जाँच नहीं हुई",
    personSame: "एक ही व्यक्ति",
    personUnclear: "स्पष्ट नहीं",
    personDifferent: "अलग व्यक्ति",
    dobMatch: "जन्मतिथि मेल खाती है",
    dobDifferent: "जन्मतिथि अलग है",
    dobYearOnly: "केवल वर्ष छपा है; पूरी तारीख़ की जाँच नहीं हो सकती",
    dobUnreadable: "जन्मतिथि पढ़ी नहीं जा सकी; इसे खुद जाँचें",
    dobMissing: "जन्मतिथि पढ़ी नहीं जा सकी; इसे खुद जाँचें",
    dobNotPrinted: "इस दस्तावेज़ पर जन्मतिथि छपी नहीं है",
    reasons: "कारण",
    whatToDo: "क्या करें",
    documentToCorrect: "क्या करें",
    fixSource: "स्रोत",
    officialGuidance: "आधिकारिक मार्गदर्शन",
    suggestion: "सुझाव",
    guidanceUnknown: "मार्गदर्शन का प्रकार उपलब्ध नहीं",
    explanation: "व्याख्या",
    explanationLanguageNote: (languageName) =>
      `यह व्याख्या ${languageName} में है, जो जाँच के लिए इस्तेमाल की गई भाषा है।`,
    languageNames: { en: "अंग्रेज़ी", hi: "हिंदी" },
    checkAgainIn: (languageName) => `${languageName} में फिर से जाँचें`,
    readAloud: "ज़ोर से सुनें",
    pause: "रोकें",
    resume: "फिर शुरू करें",
    stop: "बंद करें",
    audioUnavailable: "आपके फ़ोन पर इस भाषा के लिए ऑडियो उपलब्ध नहीं है",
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

function getDocumentLabel(copy, type) {
  if (
    typeof type === "string" &&
    Object.prototype.hasOwnProperty.call(copy.documents, type)
  ) {
    return copy.documents[type];
  }
  return copy.documents.unknown;
}

function getReasonText(language, code) {
  const reasons = STRINGS[language]?.reasons;
  if (typeof code === "string" && Object.prototype.hasOwnProperty.call(reasons, code)) {
    return reasons[code];
  }
  return reasons.generic;
}

function getPortalStatus(copy, value) {
  if (value === "match") return { tone: "good", icon: "✓", label: copy.portalMatch };
  if (value === "will_likely_fail") return { tone: "bad", icon: "×", label: copy.portalLikelyFail };
  return { tone: "neutral", icon: "i", label: copy.notChecked };
}

function getPersonStatus(copy, value) {
  if (value === "same_person") return { tone: "good", icon: "✓", label: copy.personSame };
  if (value === "unclear") return { tone: "caution", icon: "!", label: copy.personUnclear };
  if (value === "different_person") return { tone: "bad", icon: "×", label: copy.personDifferent };
  return { tone: "neutral", icon: "i", label: copy.notChecked };
}

function getDobStatus(copy, value) {
  if (value === "match") return { tone: "good", icon: "✓", label: copy.dobMatch };
  if (value === "different") return { tone: "bad", icon: "×", label: copy.dobDifferent };
  if (value === "year_only") return { tone: "caution", icon: "!", label: copy.dobYearOnly };
  if (value === "unreadable") return { tone: "caution", icon: "!", label: copy.dobUnreadable };
  if (value === "missing") return { tone: "caution", icon: "!", label: copy.dobMissing };
  if (value === "not_printed") return { tone: "neutral", icon: "i", label: copy.dobNotPrinted };
  return { tone: "neutral", icon: "i", label: copy.notChecked };
}

function findMatchingVoice(voices, language) {
  const languageCode = language === "hi" ? "hi" : "en";
  const locale = `${languageCode}-IN`.toLowerCase();
  return (
    voices.find((voice) => (voice.lang || "").toLowerCase() === locale) ||
    voices.find((voice) => (voice.lang || "").toLowerCase().startsWith(`${languageCode}-`)) ||
    voices.find((voice) => (voice.lang || "").toLowerCase() === languageCode) ||
    null
  );
}

function waitForMatchingVoice(synthesis, language) {
  return new Promise((resolve) => {
    let settled = false;
    let timerId;
    const finish = () => {
      if (settled) return;
      settled = true;
      clearTimeout(timerId);
      synthesis.removeEventListener?.("voiceschanged", finish);
      resolve(synthesis.getVoices());
    };

    timerId = setTimeout(finish, 2000);
    synthesis.addEventListener?.("voiceschanged", finish, { once: true });
    if (findMatchingVoice(synthesis.getVoices(), language)) finish();
  });
}

function StatusBlock({ title, status }) {
  return (
    <span className={`result-status result-status-${status.tone}`}>
      <span className="result-status-icon" aria-hidden="true">{status.icon}</span>
      <span className="result-status-copy">
        <span className="result-status-title">{title}</span>
        <strong>{status.label}</strong>
      </span>
    </span>
  );
}

function LanguageToggle({ language, onLanguageChange }) {
  return (
    <div
      className="language-toggle"
      role="group"
      aria-label="भाषा / Language"
      data-language={language}
    >
      <button
        className="language-option"
        type="button"
        aria-pressed={language === "hi"}
        onClick={() => onLanguageChange("hi")}
      >
        हिन्दी
      </button>
      <button
        className="language-option"
        type="button"
        aria-pressed={language === "en"}
        onClick={() => onLanguageChange("en")}
      >
        English
      </button>
    </div>
  );
}

export default function App() {
  const [photos, setPhotos] = useState({});
  const [language, setLanguage] = useState("hi");
  const [result, setResult] = useState(null);
  const [resultLanguage, setResultLanguage] = useState(null);
  const [error, setError] = useState("");
  const [checkErrorKey, setCheckErrorKey] = useState(null);
  const [checkErrorDocument, setCheckErrorDocument] = useState(null);
  const [screen, setScreen] = useState("photos");
  const [progressIndex, setProgressIndex] = useState(0);
  const [nightMode, setNightMode] = useState(false);
  const [expandedFix, setExpandedFix] = useState(null);
  const [speechState, setSpeechState] = useState("idle");
  const [speechUnavailable, setSpeechUnavailable] = useState(false);
  const requestIdRef = useRef(0);
  const requestInFlightRef = useRef(false);
  const speechUtteranceRef = useRef(null);
  const speechRequestIdRef = useRef(0);
  const copy = COPY[language];
  const uploadedCount = SLOTS.filter((slot) => photos[slot.type]).length;
  const comparisons = Array.isArray(result?.comparisons) ? result.comparisons : [];
  const portalAttentionCount = comparisons.filter(
    (comparison) => comparison?.portal === "will_likely_fail"
  ).length;
  const speechSupported = typeof window !== "undefined" &&
    "speechSynthesis" in window &&
    typeof window.SpeechSynthesisUtterance === "function";

  useEffect(() => {
    document.documentElement.lang = language;
  }, [language]);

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

  useEffect(() => {
    if (screen === "results") return;
    speechRequestIdRef.current += 1;
    speechUtteranceRef.current = null;
    if (speechSupported) window.speechSynthesis.cancel();
    setSpeechState("idle");
    setSpeechUnavailable(false);
  }, [screen, speechSupported]);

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
    setResultLanguage(null);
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

  function stopSpeech() {
    speechRequestIdRef.current += 1;
    if (speechSupported) window.speechSynthesis.cancel();
    speechUtteranceRef.current = null;
    setSpeechState("idle");
    setSpeechUnavailable(false);
  }

  async function speakExplanation() {
    const text = result?.explanation?.text;
    if (!speechSupported || typeof text !== "string" || !text.trim()) return;

    stopSpeech();
    const speechRequestId = ++speechRequestIdRef.current;
    setSpeechUnavailable(false);

    try {
      const synthesis = window.speechSynthesis;
      const voiceLanguage = resultLanguage === "hi" ? "hi" : "en";
      let voice = findMatchingVoice(synthesis.getVoices(), voiceLanguage);
      if (!voice) {
        const voices = await waitForMatchingVoice(synthesis, voiceLanguage);
        voice = findMatchingVoice(voices, voiceLanguage);
      }
      if (speechRequestId !== speechRequestIdRef.current) return;
      if (!voice) {
        setSpeechUnavailable(true);
        return;
      }

      const utterance = new window.SpeechSynthesisUtterance(text);
      utterance.lang = voiceLanguage === "hi" ? "hi-IN" : "en-IN";
      utterance.voice = voice;
      utterance.onstart = () => {
        if (speechRequestId === speechRequestIdRef.current) setSpeechState("speaking");
      };
      utterance.onend = () => {
        if (speechRequestId === speechRequestIdRef.current) setSpeechState("idle");
      };
      utterance.onerror = () => {
        if (speechRequestId === speechRequestIdRef.current) {
          setSpeechState("idle");
          setSpeechUnavailable(true);
        }
      };
      speechUtteranceRef.current = utterance;
      setSpeechState("speaking");
      synthesis.speak(utterance);
    } catch {
      if (speechRequestId === speechRequestIdRef.current) {
        setSpeechState("idle");
        setSpeechUnavailable(true);
      }
    }
  }

  function toggleSpeechPause() {
    if (!speechSupported) return;
    if (speechState === "paused") {
      window.speechSynthesis.resume();
      setSpeechState("speaking");
    } else if (speechState === "speaking") {
      window.speechSynthesis.pause();
      setSpeechState("paused");
    }
  }

  async function check() {
    if (requestInFlightRef.current) return;
    if (!photos.aadhaar) {
      setError(copy.missingAadhaar);
      return;
    }
    requestInFlightRef.current = true;
    const requestId = ++requestIdRef.current;
    const submittedLanguage = language;
    stopSpeech();
    setScreen("checking");
    setError("");
    setCheckErrorKey(null);
    setResult(null);
    setResultLanguage(null);
    setExpandedFix(null);
    try {
      const documents = Object.entries(photos).map(([type, p]) => ({ type, image: p.base64 }));
      const response = await runCheck({ language: submittedLanguage, documents });
      if (requestId !== requestIdRef.current) return;
      setResult(response);
      setResultLanguage(
        response.explanation?.language === "hi" || response.explanation?.language === "en"
          ? response.explanation.language
          : submittedLanguage
      );
      setScreen("results");
    } catch (checkError) {
      if (requestId !== requestIdRef.current || checkError?.code === "CANCELLED") return;
      const apiKey = ["unreadable", "bad_image", "nothing_to_compare"].includes(checkError?.apiError)
        ? checkError.apiError
        : null;
      setCheckErrorKey(apiKey || ERROR_STRING_KEYS[checkError?.code] || "generic");
      setCheckErrorDocument(checkError?.document || null);
      setScreen("error");
    } finally {
      if (requestId === requestIdRef.current) requestInFlightRef.current = false;
    }
  }

  function cancelCheck() {
    stopSpeech();
    requestIdRef.current += 1;
    requestInFlightRef.current = false;
    cancelCurrentCheck();
    setError("");
    setCheckErrorKey(null);
    setScreen("photos");
  }

  function backToPhotos() {
    stopSpeech();
    setError("");
    setCheckErrorKey(null);
    setScreen("photos");
  }

  function startOver() {
    if (result && !window.confirm(copy.startOverConfirm)) return;
    stopSpeech();
    setPhotos({});
    setResult(null);
    setResultLanguage(null);
    setError("");
    setCheckErrorKey(null);
    setExpandedFix(null);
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
          <LanguageToggle language={language} onLanguageChange={setLanguage} />
          <button
            className="theme-toggle theme-icon"
            type="button"
            aria-pressed={nightMode}
            aria-label={nightMode ? copy.lightMode : copy.darkMode}
            title={nightMode ? copy.lightMode : copy.darkMode}
            onClick={() => setNightMode((enabled) => !enabled)}
          >
            {nightMode ? (
              <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"><circle cx="12" cy="12" r="4" /><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" /></svg>
            ) : (
              <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z" /></svg>
            )}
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
                    <label className="empty-preview empty-preview-button">
                      <span aria-hidden="true">＋</span>
                      <span className="visually-hidden">{`${copy.gallery}: ${slot.label[language]}`}</span>
                      <input
                        type="file"
                        accept="image/*"
                        onChange={(event) => handleFileChange(slot.type, event)}
                      />
                    </label>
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
          <div className="check-bar">
            <button className="check-button" disabled={!photos.aadhaar || !(photos.passbook || photos.marksheet)} onClick={check}>
            {copy.check}
          </button>
            <p className="check-time">{copy.checkTime}</p>
          </div>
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
          <p>
            {(() => {
              const message = STRINGS[language].errors[checkErrorKey] || STRINGS[language].errors.generic;
              if (typeof message !== "function") return message;
              const slot = SLOTS.find((item) => item.type === checkErrorDocument);
              return message(slot ? slot.label[language] : language === "hi" ? "दस्तावेज़" : "document");
            })()}
          </p>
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
          <section className="results-summary" aria-label={copy.resultsTitle}>
            <span className="results-summary-icon" aria-hidden="true">i</span>
            <div>
              <h3>{copy.attentionSummary(portalAttentionCount, comparisons.length)}</h3>
              <p>{copy.attentionNote}</p>
            </div>
          </section>
          <p className="results-privacy">{copy.resultsPrivacy}</p>

          <section className="results-section">
            <h3>{copy.documentDetails}</h3>
            <div className="document-results">
              {(Array.isArray(result?.documents) ? result.documents : [])
                .filter(Boolean)
                .map((document, index) => {
                  const name = document?.fields?.name;
                  const dob = document?.fields?.dob;
                  const nameHasValue = typeof name?.value === "string" && name.value.length > 0;
                  const dobHasValue = typeof dob?.value === "string" && dob.value.length > 0;
                  return (
                    <article
                      className="document-result-card"
                      key={`${typeof document.type === "string" ? document.type : "document"}-${index}`}
                    >
                      <h4>{getDocumentLabel(copy, document.type)}</h4>
                      <div className="extracted-field">
                        <span className="extracted-field-label">{copy.name}</span>
                        <strong className={nameHasValue ? "" : "result-value-missing"}>
                          {nameHasValue ? name.value : copy.notAvailable}
                        </strong>
                        {name?.reading === "check" && (
                          <span className="reading-tag reading-tag-check">
                            <span aria-hidden="true">!</span>
                            {copy.pleaseCheck}
                          </span>
                        )}
                        {name?.reading === "typed" && (
                          <span className="reading-tag reading-tag-typed">
                            <span aria-hidden="true">✎</span>
                            {copy.typedByYou}
                          </span>
                        )}
                      </div>
                      <div className="extracted-field">
                        <span className="extracted-field-label">{copy.dob}</span>
                        <strong className={dobHasValue ? "" : "result-value-missing"}>
                          {dobHasValue ? dob.value : copy.notAvailable}
                        </strong>
                        {dob?.reading === "check" && (
                          <span className="reading-tag reading-tag-check">
                            <span aria-hidden="true">!</span>
                            {copy.pleaseCheck}
                          </span>
                        )}
                        {dob?.reading === "typed" && (
                          <span className="reading-tag reading-tag-typed">
                            <span aria-hidden="true">✎</span>
                            {copy.typedByYou}
                          </span>
                        )}
                      </div>
                    </article>
                  );
                })}
            </div>
          </section>

          <section className="results-section">
            <h3>{copy.comparisons}</h3>
            <div className="comparison-results">
              {comparisons.map((comparison, index) => {
                const row = comparison || {};
                const fix = row.fix && typeof row.fix === "object" ? row.fix : null;
                const isName = row.field === "name";
                const isDob = row.field === "dob";
                const secondStatus = isName
                  ? getPersonStatus(copy, row.person)
                  : isDob
                    ? getDobStatus(copy, row.dob)
                    : { tone: "neutral", icon: "i", label: copy.notChecked };
                const secondLabel = isName
                  ? copy.samePerson
                  : isDob
                    ? copy.dob
                    : copy.unknown;
                const isExpanded = expandedFix === index;
                const fixDetailsId = `fix-details-${index}`;
                const referenceAvailable =
                  typeof row.reference === "string" && row.reference.length > 0;
                const valueAvailable = typeof row.value === "string" && row.value.length > 0;
                const reasonList = Array.isArray(row.reasons) ? row.reasons : [];
                const comparisonBody = (
                  <div className="comparison-content">
                    <div className="comparison-heading">
                      <strong>
                        {isName
                          ? copy.nameComparison
                          : isDob
                            ? copy.dobComparison
                            : copy.otherComparison}
                      </strong>
                    </div>
                    <span className="comparison-values">
                      <span className="comparison-value">
                        <span className="comparison-value-label">{copy.documents.aadhaar}</span>
                        <strong className={referenceAvailable ? "" : "result-value-missing"}>
                          {referenceAvailable ? row.reference : copy.notAvailable}
                        </strong>
                      </span>
                      <span className="comparison-divider" aria-hidden="true">→</span>
                      <span className="comparison-value">
                        <span className="comparison-value-label">
                          {getDocumentLabel(copy, row.document)}
                        </span>
                        <strong className={valueAvailable ? "" : "result-value-missing"}>
                          {valueAvailable ? row.value : copy.notAvailable}
                        </strong>
                      </span>
                    </span>
                    <span className="comparison-status-grid">
                      <StatusBlock
                        title={copy.portalCheck}
                        status={getPortalStatus(copy, row.portal)}
                      />
                      <StatusBlock title={secondLabel} status={secondStatus} />
                    </span>
                  </div>
                );

                return (
                  <article className="comparison-card" key={`${row.document || "comparison"}-${row.field || "unknown"}-${index}`}>
                    {comparisonBody}
                    {reasonList.length > 0 && (
                      <div className="comparison-reasons">
                        <h4>{copy.reasons}</h4>
                        <ul>
                          {reasonList.map((reason, reasonIndex) => (
                            <li key={`${String(reason)}-${reasonIndex}`}>
                              {getReasonText(language, reason)}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                    {fix && (
                      <button
                        className="fix-toggle"
                        type="button"
                        aria-expanded={isExpanded}
                        aria-controls={fixDetailsId}
                        onClick={() => setExpandedFix(isExpanded ? null : index)}
                      >
                        <span>{copy.whatToDo}</span>
                        <svg
                          className="fix-chevron"
                          viewBox="0 0 24 24"
                          width="24"
                          height="24"
                          fill="none"
                          aria-hidden="true"
                          focusable="false"
                        >
                          <path
                            d="m6 9 6 6 6-6"
                            stroke="currentColor"
                            strokeWidth="2"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                          />
                        </svg>
                      </button>
                    )}
                    {fix && (
                      <div className="fix-panel" id={fixDetailsId} aria-hidden={!isExpanded}>
                        <div className="fix-panel-inner">
                          <div className="fix-details">
                            <p className="fix-detail-row">
                              <strong>{copy.documentToCorrect}:</strong>
                              <span className="fix-detail-value">
                                {fix.text || fix.change || copy.notAvailable}
                              </span>
                            </p>
                            <p className="fix-detail-row">
                              <strong>{copy.fixSource}:</strong>
                              <span className="fix-detail-value">
                                {typeof fix.source === "string" && fix.source.length > 0
                                  ? fix.source
                                  : copy.notAvailable}
                              </span>
                            </p>
                            <div className="fix-guidance">
                              <span
                                className={`guidance-tag ${
                                  fix.binding === true
                                    ? "guidance-tag-official"
                                    : fix.binding === false
                                      ? "guidance-tag-suggestion"
                                      : "guidance-tag-unknown"
                                }`}
                              >
                                <span className="guidance-icon" aria-hidden="true">
                                  {fix.binding === true ? "✓" : fix.binding === false ? "i" : "?"}
                                </span>
                                <span>
                                  {fix.binding === true
                                    ? copy.officialGuidance
                                    : fix.binding === false
                                      ? copy.suggestion
                                      : copy.guidanceUnknown}
                                </span>
                              </span>
                              {fix.binding === true && (
                                <p className="guidance-explanation">
                                  {STRINGS[language].fixExplanations.official}
                                </p>
                              )}
                              {fix.binding === false && (
                                <p className="guidance-explanation">
                                  {STRINGS[language].fixExplanations.suggestion}
                                </p>
                              )}
                            </div>
                          </div>
                        </div>
                      </div>
                    )}
                  </article>
                );
              })}
            </div>
          </section>

          <section className="explanation-card">
            <h3>{copy.explanation}</h3>
            <p className="explanation-language-note">
              {copy.explanationLanguageNote(
                resultLanguage ? copy.languageNames[resultLanguage] : copy.notAvailable
              )}
            </p>
            <p className="explanation-text">
              {typeof result?.explanation?.text === "string" && result.explanation.text.length > 0
                ? result.explanation.text
                : copy.notAvailable}
            </p>
            {speechSupported && typeof result?.explanation?.text === "string" &&
              result.explanation.text.trim().length > 0 && (
                <div className="speech-controls">
                  <button className="secondary-action" type="button" onClick={speakExplanation}>
                    {copy.readAloud}
                  </button>
                  <button
                    className="secondary-action"
                    type="button"
                    onClick={toggleSpeechPause}
                    disabled={speechState === "idle"}
                  >
                    {speechState === "paused" ? copy.resume : copy.pause}
                  </button>
                  <button
                    className="secondary-action"
                    type="button"
                    onClick={stopSpeech}
                    disabled={speechState === "idle"}
                  >
                    {copy.stop}
                  </button>
                </div>
              )}
            {speechUnavailable && (
              <p className="audio-unavailable" role="status">{copy.audioUnavailable}</p>
            )}
            {resultLanguage && language !== resultLanguage && (
              <button className="check-again-button" type="button" onClick={check}>
                {copy.checkAgainIn(copy.languageNames[language])}
              </button>
            )}
          </section>

          <button className="check-button results-start-over" type="button" onClick={startOver}>
            {copy.startOver}
          </button>
        </section>
      )}
    </main>
  );
}
