import { useEffect, useRef, useState } from "react";
import App from "./App.jsx";
import { FAQ, PRIVACY, SHELL } from "./pages.js";
import "./shell.css";

const SIZES = [
  { key: "small", zoom: 0.9 },
  { key: "normal", zoom: 1 },
  { key: "large", zoom: 1.2 },
];
const REPO_URL = "https://github.com/Bhavex/ek-naam";

function readSetting(key, fallback) {
  try {
    return window.localStorage.getItem(key) ?? fallback;
  } catch {
    return fallback;
  }
}

function saveSetting(key, value) {
  try {
    window.localStorage.setItem(key, value);
  } catch {
    return;
  }
}

function routeFromHash() {
  const hash = window.location.hash.replace(/^#\/?/, "");
  if (hash === "") return "home";
  if (hash === "faq") return "faq";
  if (hash === "privacy") return "privacy";
  return "notFound";
}

function useDocumentLanguage() {
  const [language, setLanguage] = useState(document.documentElement.lang === "en" ? "en" : "hi");
  useEffect(() => {
    const observer = new MutationObserver(() => {
      setLanguage(document.documentElement.lang === "en" ? "en" : "hi");
    });
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
    return () => observer.disconnect();
  }, []);
  return language;
}

function Faq({ language }) {
  const content = FAQ[language];
  return (
    <section className="info-page">
      <h1>{content.title}</h1>
      {content.items.map((item) => (
        <details className="faq-item" key={item.q}>
          <summary>{item.q}</summary>
          <p>{item.a}</p>
        </details>
      ))}
    </section>
  );
}

function Privacy({ language }) {
  const content = PRIVACY[language];
  return (
    <section className="info-page">
      <h1>{content.title}</h1>
      <p className="info-intro">{content.intro}</p>
      {content.sections.map((section) => (
        <div className="info-section" key={section.h}>
          <h2>{section.h}</h2>
          <p>{section.p}</p>
        </div>
      ))}
    </section>
  );
}

function NotFound({ text }) {
  return (
    <section className="info-page">
      <h1>{text.notFoundTitle}</h1>
      <p>{text.notFoundBody}</p>
    </section>
  );
}

export default function Shell() {
  const language = useDocumentLanguage();
  const text = SHELL[language];
  const [route, setRoute] = useState(routeFromHash);
  const [size, setSize] = useState(() => readSetting("ek-naam-size", "normal"));
  const [contrast, setContrast] = useState(() => readSetting("ek-naam-contrast", "off") === "on");
  const [showTop, setShowTop] = useState(false);
  const mainRef = useRef(null);

  useEffect(() => {
    const url = import.meta.env.VITE_API_URL;
    if (!url || import.meta.env.VITE_USE_MOCK === "true") return;
    fetch(url, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ warm: true }),
    }).catch(() => {});
  }, []);

  useEffect(() => {
    const onHash = () => {
      setRoute(routeFromHash());
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  useEffect(() => {
    document.title = text.titles[route];
  }, [route, text]);

  useEffect(() => {
    const zoom = SIZES.find((item) => item.key === size)?.zoom ?? 1;
    document.documentElement.style.setProperty("--text-zoom", String(zoom));
    saveSetting("ek-naam-size", size);
  }, [size]);

  useEffect(() => {
    if (contrast) document.documentElement.dataset.contrast = "high";
    else delete document.documentElement.dataset.contrast;
    saveSetting("ek-naam-contrast", contrast ? "on" : "off");
  }, [contrast]);

  useEffect(() => {
    const onScroll = () => setShowTop(window.scrollY > 600);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  function skipToMain(event) {
    event.preventDefault();
    mainRef.current?.focus();
    mainRef.current?.scrollIntoView();
  }

  return (
    <>
      <a className="skip-link" href="#main" onClick={skipToMain}>
        {text.skip}
      </a>
      <div className="gov-strip" role="region" aria-label={text.textSize}>
        <p className="gov-strip-note">{text.disclaimer}</p>
        <div className="gov-strip-controls">
          <div className="size-group" role="group" aria-label={text.textSize}>
            {SIZES.map((item) => (
              <button
                key={item.key}
                type="button"
                className={`size-button size-${item.key}`}
                aria-pressed={size === item.key}
                aria-label={text[item.key === "small" ? "smaller" : item.key === "large" ? "larger" : "normal"]}
                onClick={() => setSize(item.key)}
              >
                {item.key === "small" ? "A-" : item.key === "large" ? "A+" : "A"}
              </button>
            ))}
          </div>
          <button
            type="button"
            className="contrast-button"
            aria-pressed={contrast}
            onClick={() => setContrast((value) => !value)}
          >
            {text.contrast}
          </button>
        </div>
      </div>

      <div id="main" className="shell-main" tabIndex={-1} ref={mainRef}>
        {route !== "home" && (
          <a className="back-link" href="#/">
            ← {text.back}
          </a>
        )}
        <div hidden={route !== "home"}>
          <App />
        </div>
        {route === "faq" && <Faq language={language} />}
        {route === "privacy" && <Privacy language={language} />}
        {route === "notFound" && <NotFound text={text} />}
      </div>

      <footer className="site-footer">
        <nav className="footer-links" aria-label="Footer">
          <a href="#/">{text.home}</a>
          <a href="#/faq">{text.faq}</a>
          <a href="#/privacy">{text.privacy}</a>
          <a href={REPO_URL} target="_blank" rel="noreferrer">
            {text.source}
          </a>
        </nav>
        <div className="footer-help">
          <p className="footer-heading">{text.helpTitle}</p>
          <a href="tel:1947">{text.uidai}</a>
          <a href="https://scholarships.gov.in" target="_blank" rel="noreferrer">
            {text.nsp}
          </a>
        </div>
        <p className="footer-meta">
          {text.disclaimer} {text.madeFor}
        </p>
        <p className="footer-meta">
          {text.updated}: <time dateTime={__BUILD_DATE__}>{__BUILD_DATE__}</time>
        </p>
      </footer>

      {showTop && (
        <button type="button" className="to-top" aria-label={text.top} onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}>
          ↑
        </button>
      )}
    </>
  );
}
