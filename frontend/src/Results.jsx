import "./results.css";

const TEXT = {
  en: {
    title: "Your result",
    needFix: (count) => (count === 1 ? "1 document needs fixing" : `${count} documents need fixing`),
    needFixNote: "Fix it before you apply. Your photos weren't stored.",
    needCheck: "Check your original documents",
    needCheckNote: "Some details couldn't be confirmed. Your photos weren't stored.",
    allGood: "Your documents match",
    allGoodNote: "The names and dates match your Aadhaar. Your photos weren't stored.",
    docs: { aadhaar: "Aadhaar", marksheet: "Class 12 marksheet", passbook: "Bank passbook" },
    badge: { fail: "Will likely fail", check: "Check original", ok: "Matches" },
    name: "Name",
    birth: "Birth date",
    dob: {
      different: "Different",
      year_only: "Only the year is printed",
      unreadable: "Couldn't read",
      missing: "Not found",
    },
    meaning: {
      same_person: "Same person, but the portal checks spelling exactly.",
      unclear: "We can't tell if this is the same person. Check your original document.",
      different_person: "These look like different names. Check your original document.",
      dob_different: "The birth date doesn't match your Aadhaar.",
      dob_swapped: "The day and month may be swapped.",
    },
    official: "Official guidance",
    suggestion: "Suggestion, not official guidance",
    aadhaarDob: "Aadhaar birth date",
    aadhaarDobNote: "Retake the Aadhaar photo flat and in good light to check the birth date.",
    listen: "Listen",
    stop: "Stop",
    audioUnavailable: "Read aloud isn't available on this phone.",
    checkAgainIn: (name) => `Check again in ${name}`,
    languageName: "English",
    startOver: "Start over",
  },
  hi: {
    title: "आपका नतीजा",
    needFix: (count) => `${count} दस्तावेज़ में सुधार ज़रूरी है`,
    needFixNote: "आवेदन से पहले इसे ठीक करवाएँ। आपकी फ़ोटो सेव नहीं की गईं।",
    needCheck: "अपने मूल दस्तावेज़ जाँचें",
    needCheckNote: "कुछ जानकारी पक्की नहीं हो सकी। आपकी फ़ोटो सेव नहीं की गईं।",
    allGood: "आपके दस्तावेज़ मेल खाते हैं",
    allGoodNote: "नाम और तारीख आपके आधार से मेल खाते हैं। आपकी फ़ोटो सेव नहीं की गईं।",
    docs: { aadhaar: "आधार", marksheet: "कक्षा 12 की मार्कशीट", passbook: "बैंक पासबुक" },
    badge: { fail: "रिजेक्ट हो सकता है", check: "मूल दस्तावेज़ देखें", ok: "मेल खाता है" },
    name: "नाम",
    birth: "जन्मतिथि",
    dob: {
      different: "अलग है",
      year_only: "केवल साल छपा है",
      unreadable: "पढ़ा नहीं जा सका",
      missing: "नहीं मिला",
    },
    meaning: {
      same_person: "व्यक्ति एक ही है, लेकिन पोर्टल नामों का सटीक मिलान करता है।",
      unclear: "हम पक्का नहीं कह सकते कि यह एक ही व्यक्ति है। अपना मूल दस्तावेज़ देखें।",
      different_person: "ये नाम अलग लगते हैं। अपना मूल दस्तावेज़ देखें।",
      dob_different: "जन्मतिथि आपके आधार से मेल नहीं खाती।",
      dob_swapped: "दिन और महीने का क्रम उलटा हो सकता है।",
    },
    official: "आधिकारिक मार्गदर्शन",
    suggestion: "सुझाव, आधिकारिक मार्गदर्शन नहीं",
    aadhaarDob: "आधार पर जन्मतिथि",
    aadhaarDobNote: "जन्मतिथि जाँचने के लिए आधार की फ़ोटो समतल रखकर अच्छी रोशनी में फिर से लें।",
    listen: "सुनें",
    stop: "रोकें",
    audioUnavailable: "इस फ़ोन पर सुनने की सुविधा उपलब्ध नहीं है।",
    checkAgainIn: (name) => `${name} में फिर से जाँचें`,
    languageName: "हिन्दी",
    startOver: "फिर से शुरू करें",
  },
};

function normalizeWord(word) {
  return word.toLocaleLowerCase().replace(/[^\p{L}\p{M}]/gu, "");
}

function Highlighted({ text, other }) {
  if (typeof text !== "string" || !text) return null;
  const devanagari = /[\u0900-\u097F]/;
  if (typeof other === "string" && devanagari.test(text) !== devanagari.test(other)) return text;
  const otherWords = new Set(
    (typeof other === "string" ? other : "").split(/\s+/).map(normalizeWord).filter(Boolean)
  );
  return text.split(/(\s+)/).map((part, index) => {
    const word = normalizeWord(part);
    if (!word || otherWords.has(word)) return <span key={index}>{part}</span>;
    return (
      <mark key={index} className="word-diff">
        {part}
      </mark>
    );
  });
}

function formatDate(value, language) {
  if (typeof value !== "string" || !value) return null;
  if (/^\d{4}$/.test(value)) return value;
  const match = value.match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if (!match) return value;
  const date = new Date(Date.UTC(Number(match[1]), Number(match[2]) - 1, Number(match[3])));
  return new Intl.DateTimeFormat(language === "hi" ? "hi-IN" : "en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  }).format(date);
}

function documentStatus(name, dob) {
  if (name?.portal === "will_likely_fail" || dob?.portal === "will_likely_fail") return "fail";
  if (
    (name && name.person && name.person !== "same_person") ||
    (dob && ["different", "unreadable", "year_only", "missing"].includes(dob.dob))
  ) {
    return "check";
  }
  return "ok";
}

function FixLine({ fix, text, language }) {
  const sentence = fix?.texts?.[language] || fix?.text || fix?.change;
  if (!sentence) return null;
  return (
    <p className="result-fix">
      <span>{sentence}</span>
      <span className="result-source">
        {fix.binding ? `${text.official}${fix.source ? ` · ${fix.source}` : ""}` : text.suggestion}
      </span>
    </p>
  );
}

function DocumentCard({ type, name, dob, language, text }) {
  const status = documentStatus(name, dob);
  const dobStatus = dob?.dob;
  const showDob =
    dob && dobStatus !== "not_printed" && !(dobStatus === "unreadable" && !dob.reference && dob.value);
  const meaning =
    name && name.portal === "will_likely_fail" && name.person
      ? text.meaning[name.person]
      : name && name.person && name.person !== "same_person"
        ? text.meaning[name.person]
        : null;

  return (
    <article className="result-card">
      <div className="result-card-top">
        <h3>{text.docs[type] || type}</h3>
        <span className={`result-badge result-badge-${status}`}>{text.badge[status]}</span>
      </div>

      {name && (
        <dl className="result-rows">
          <dt>{text.docs.aadhaar}</dt>
          <dd>
            <Highlighted text={name.reference} other={name.value} />
          </dd>
          <dt>{text.docs[type] || type}</dt>
          <dd>
            <Highlighted text={name.value} other={name.reference} />
          </dd>
          {showDob && (
            <>
              <dt>{text.birth}</dt>
              <dd className="result-dob">
                {dobStatus === "match" && formatDate(dob.value, language)}
                {dobStatus === "different" && (
                  <>
                    <mark className="word-diff">{formatDate(dob.value, language)}</mark>
                    <span className="result-dob-ref">
                      {text.docs.aadhaar}: {formatDate(dob.reference, language)}
                    </span>
                  </>
                )}
                {["year_only", "unreadable", "missing"].includes(dobStatus) && (
                  <span className="result-muted">{text.dob[dobStatus]}</span>
                )}
              </dd>
            </>
          )}
        </dl>
      )}

      {(meaning || name?.fix) && (
        <div className="result-note">
          {meaning && <p className="result-meaning">{meaning}</p>}
          <FixLine fix={name?.fix} text={text} language={language} />
        </div>
      )}

      {dobStatus === "different" && (
        <div className="result-note">
          <p className="result-meaning">
            {text.meaning.dob_different}
            {dob.reasons?.includes("day_month_swapped") ? ` ${text.meaning.dob_swapped}` : ""}
          </p>
          <FixLine fix={dob.fix} text={text} language={language} />
        </div>
      )}
    </article>
  );
}

export default function Results({
  result,
  language,
  resultLanguage,
  speechSupported,
  speechState,
  speechUnavailable,
  onListen,
  onStop,
  onCheckAgain,
  onStartOver,
}) {
  const text = TEXT[language] || TEXT.en;
  const comparisons = Array.isArray(result?.comparisons) ? result.comparisons.filter(Boolean) : [];
  const types = [...new Set(comparisons.map((row) => row.document).filter(Boolean))];
  const cards = types.map((type) => ({
    type,
    name: comparisons.find((row) => row.document === type && row.field === "name"),
    dob: comparisons.find((row) => row.document === type && row.field === "dob"),
  }));
  const statuses = cards.map((card) => documentStatus(card.name, card.dob));
  const fixTargets = [
    ...new Set(
      cards.flatMap((card) =>
        [card.name, card.dob]
          .filter((row) => row?.portal === "will_likely_fail")
          .map((row) => (text.docs[row.fix?.change] ? row.fix.change : card.type))
      )
    ),
  ];
  const failCount = fixTargets.length;
  const overall = failCount > 0 ? "fail" : statuses.includes("check") ? "check" : "ok";
  const aadhaarDobMissing = comparisons.some(
    (row) => row.field === "dob" && row.dob === "unreadable" && !row.reference && row.value
  );
  const explanation = (result?.explanations?.[language] || result?.explanation?.text || "").trim();
  const speaking = speechState !== "idle";

  return (
    <section className="results-v2" aria-labelledby="results-title">
      <h2 id="results-title">{text.title}</h2>

      <div className={`result-summary result-summary-${overall}`} role="status">
        <p className="result-summary-title">
          {overall === "fail"
            ? `${text.needFix(failCount)}: ${fixTargets.map((type) => text.docs[type] || type).join(", ")}`
            : overall === "check"
              ? text.needCheck
              : text.allGood}
        </p>
        <p className="result-summary-note">
          {overall === "fail" ? text.needFixNote : overall === "check" ? text.needCheckNote : text.allGoodNote}
        </p>
      </div>

      {cards.map((card) => (
        <DocumentCard key={card.type} {...card} language={language} text={text} />
      ))}

      {aadhaarDobMissing && (
        <article className="result-card result-card-small">
          <div className="result-card-top">
            <h3>{text.aadhaarDob}</h3>
            <span className="result-badge result-badge-check">{text.dob.unreadable}</span>
          </div>
          <p className="result-muted">{text.aadhaarDobNote}</p>
        </article>
      )}


      <div className="result-actions">
        {speechSupported && explanation && (
          <button
            className="result-button result-button-primary"
            type="button"
            aria-pressed={speaking}
            onClick={speaking ? onStop : () => onListen(explanation, language)}
          >
            <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              {speaking ? (
                <rect x="6" y="6" width="12" height="12" rx="2" />
              ) : (
                <path d="M11 5 6 9H3v6h3l5 4V5zM15.5 8.5a5 5 0 0 1 0 7M18.5 5.5a9 9 0 0 1 0 13" />
              )}
            </svg>
            {speaking ? text.stop : text.listen}
          </button>
        )}
        <button className="result-button" type="button" onClick={onStartOver}>
          {text.startOver}
        </button>
      </div>
      {speechUnavailable && (
        <p className="result-muted" role="status">
          {text.audioUnavailable}
        </p>
      )}
    </section>
  );
}
