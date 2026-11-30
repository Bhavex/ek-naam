import { useEffect, useRef, useState } from "react";
import App from "./App.jsx";
import { FAQ, HELP, HOW, PRIVACY, SHELL } from "./pages.js";
import "./shell.css";

const SIZES = [
  { key: "small", zoom: 0.9, label: "A-" },
  { key: "normal", zoom: 1, label: "A" },
  { key: "large", zoom: 1.2, label: "A+" },
];
const ROUTES = ["faq", "privacy", "how", "help"];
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
  return ROUTES.includes(hash) ? hash : "notFound";
}

function Segmented({ label, options, value, onChange }) {
  return (
    <div className="menu-setting">
      <span>{label}</span>
      <div className="segmented" role="group" aria-label={label}>
        {options.map((option) => (
          <button
            key={option.value}
            type="button"
            aria-pressed={value === option.value}
            onClick={() => onChange(option.value)}
          >
            {option.label}
          </button>
        ))}
      </div>
    </div>
  );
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

function How({ language, text }) {
  const content = HOW[language];
  return (
    <section className="info-page">
      <h1>{content.title}</h1>
      <ol className="how-steps">
        {content.steps.map((step) => (
          <li key={step.h}>
            <h2>{step.h}</h2>
            <p>{step.p}</p>
          </li>
        ))}
      </ol>
      <p className="info-intro">{content.note}</p>
      <a className="info-cta" href="#/">
        {text.home}
      </a>
    </section>
  );
}

function Help({ language }) {
  const content = HELP[language];
  return (
    <section className="info-page">
      <h1>{content.title}</h1>
      <p className="info-intro">{content.intro}</p>
      {content.items.map((item) => (
        <div className="info-section" key={item.h}>
          <h2>{item.h}</h2>
          <p>{item.p}</p>
          {item.href && (
            <a href={item.href} target={item.href.startsWith("http") ? "_blank" : undefined} rel="noreferrer">
              {item.link}
            </a>
          )}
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
      <a className="info-cta" href="#/">
        {text.home}
      </a>
    </section>
  );
}

export default function Shell() {
  const [language, setLanguage] = useState(() => (readSetting("ek-naam-language", "hi") === "en" ? "en" : "hi"));
  const [nightMode, setNightMode] = useState(() => readSetting("ek-naam-theme", "light") === "dark");
  const [size, setSize] = useState(() => readSetting("ek-naam-size", "normal"));
  const [contrast, setContrast] = useState(() => readSetting("ek-naam-contrast", "off") === "on");
  const [route, setRoute] = useState(routeFromHash);
  const [menuOpen, setMenuOpen] = useState(false);
  const [showTop, setShowTop] = useState(false);
  const mainRef = useRef(null);
  const menuButtonRef = useRef(null);
  const menuRef = useRef(null);
  const text = SHELL[language];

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
      setMenuOpen(false);
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  useEffect(() => {
    document.title = text.titles[route];
  }, [route, text]);

  useEffect(() => {
    document.documentElement.lang = language;
    saveSetting("ek-naam-language", language);
  }, [language]);

  useEffect(() => {
    saveSetting("ek-naam-theme", nightMode ? "dark" : "light");
  }, [nightMode]);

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

  useEffect(() => {
    if (!menuOpen) return undefined;
    document.body.style.overflow = "hidden";
    menuRef.current?.querySelector("a, button")?.focus();
    const onKey = (event) => {
      if (event.key === "Escape") {
        setMenuOpen(false);
        menuButtonRef.current?.focus();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => {
      document.body.style.overflow = "";
      window.removeEventListener("keydown", onKey);
    };
  }, [menuOpen]);

  function skipToMain(event) {
    event.preventDefault();
    mainRef.current?.focus();
    mainRef.current?.scrollIntoView();
  }

  function closeMenu() {
    setMenuOpen(false);
    menuButtonRef.current?.focus();
  }

  const menuLinks = [
    { href: "#/", label: text.home, route: "home" },
    { href: "#/how", label: text.how, route: "how" },
    { href: "#/faq", label: text.faq, route: "faq" },
    { href: "#/privacy", label: text.privacy, route: "privacy" },
    { href: "#/help", label: text.help, route: "help" },
  ];

  return (
    <>
      <a className="skip-link" href="#main" onClick={skipToMain}>
        {text.skip}
      </a>

      <header className="top-bar">
        <a className="brand" href="#/" aria-label="Ek Naam">
          <span className="brand-mark" aria-hidden="true">
            ए
          </span>
          <span className="brand-name">Ek Naam</span>
        </a>
        <div className="top-actions">
          <button
            type="button"
            className="top-button lang-button"
            onClick={() => setLanguage(language === "hi" ? "en" : "hi")}
            aria-label={language === "hi" ? "Switch to English" : "हिन्दी में बदलें"}
          >
            {language === "hi" ? "EN" : "हिं"}
          </button>
          <button
            ref={menuButtonRef}
            type="button"
            className="top-button"
            aria-label={text.menu}
            aria-expanded={menuOpen}
            aria-controls="site-menu"
            onClick={() => setMenuOpen(true)}
          >
            <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
              <path d="M4 7h16M4 12h16M4 17h16" />
            </svg>
          </button>
        </div>
      </header>

      {menuOpen && (
        <div className="menu-backdrop" onClick={closeMenu}>
          <nav
            id="site-menu"
            ref={menuRef}
            className="menu-sheet"
            role="dialog"
            aria-modal="true"
            aria-label={text.menu}
            onClick={(event) => event.stopPropagation()}
          >
            <div className="menu-head">
              <span className="brand">
                <span className="brand-mark" aria-hidden="true">
                  ए
                </span>
                <span className="brand-name">Ek Naam</span>
              </span>
              <button type="button" className="top-button" aria-label={text.close} onClick={closeMenu}>
                <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
                  <path d="M6 6l12 12M18 6 6 18" />
                </svg>
              </button>
            </div>
            <ul className="menu-links">
              {menuLinks.map((link) => (
                <li key={link.href}>
                  <a
                    href={link.href}
                    aria-current={route === link.route ? "page" : undefined}
                    onClick={() => setMenuOpen(false)}
                  >
                    {link.label}
                  </a>
                </li>
              ))}
            </ul>
            <p className="menu-section">{text.settings}</p>
            <Segmented
              label={text.language}
              value={language}
              onChange={setLanguage}
              options={[
                { value: "hi", label: "हिन्दी" },
                { value: "en", label: "English" },
              ]}
            />
            <Segmented
              label={text.theme}
              value={nightMode ? "dark" : "light"}
              onChange={(value) => setNightMode(value === "dark")}
              options={[
                { value: "light", label: text.light },
                { value: "dark", label: text.dark },
              ]}
            />
            <Segmented
              label={text.textSize}
              value={size}
              onChange={setSize}
              options={SIZES.map((item) => ({ value: item.key, label: item.label }))}
            />
            <Segmented
              label={text.contrast}
              value={contrast ? "on" : "off"}
              onChange={(value) => setContrast(value === "on")}
              options={[
                { value: "off", label: text.off },
                { value: "on", label: text.on },
              ]}
            />
            <p className="menu-foot">{text.disclaimer}</p>
          </nav>
        </div>
      )}

      <div id="main" className="shell-main" tabIndex={-1} ref={mainRef}>
        <div hidden={route !== "home"}>
          <App language={language} nightMode={nightMode} />
        </div>
        {route === "faq" && <Faq language={language} />}
        {route === "privacy" && <Privacy language={language} />}
        {route === "how" && <How language={language} text={text} />}
        {route === "help" && <Help language={language} />}
        {route === "notFound" && <NotFound text={text} />}
      </div>

      <footer className="site-footer">
        <p>
          {text.disclaimer} · <a href={REPO_URL} target="_blank" rel="noreferrer">{text.source}</a> ·{" "}
          {text.updated} <time dateTime={__BUILD_DATE__}>{__BUILD_DATE__}</time> · build {__BUILD_COMMIT__}
        </p>
      </footer>

      {showTop && (
        <button
          type="button"
          className="to-top"
          aria-label={text.top}
          onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}
        >
          ↑
        </button>
      )}
    </>
  );
}
