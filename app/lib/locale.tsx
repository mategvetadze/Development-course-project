"use client";

import { createContext, ReactNode, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { Locale, translateServiceText, validLocale } from "./translations";

type LocaleContext = {
  locale: Locale;
  setLocale: (value: Locale) => void;
  t: (ka: string, en: string) => string;
  serviceText: (value: string) => string;
};
const Context = createContext<LocaleContext>({locale: "ka", setLocale: () => {}, t: ka => ka, serviceText: value => value});

export function LocaleProvider({initialLocale = "ka", children}: {initialLocale?: Locale; children: ReactNode}) {
  const [locale, update] = useState<Locale>(initialLocale);
  const setLocale = useCallback((value: Locale) => {
    const next = validLocale(value);
    update(next);
    document.documentElement.lang = next;
    document.cookie = `cc_locale=${next}; Path=/; Max-Age=31536000; SameSite=Lax`;
    try { localStorage.setItem("cc_locale", next); } catch { /* Cookie remains the server-rendered preference. */ }
  }, []);
  useEffect(() => {
    // SSR already uses the cookie. Local storage is only a fallback if absent.
    if (!document.cookie.split(";").some(part => part.trim().startsWith("cc_locale="))) {
      try {const saved = localStorage.getItem("cc_locale"); if (saved) setLocale(validLocale(saved));} catch { /* Keep Georgian default. */ }
    }
  }, [setLocale]);
  const value = useMemo(() => ({locale, setLocale, t: (ka: string, en: string) => locale === "en" ? en : ka,
    serviceText: (text: string) => translateServiceText(text, locale)}), [locale, setLocale]);
  return <Context.Provider value={value}>{children}</Context.Provider>;
}

export const useLocale = () => useContext(Context);

export function SkipLink() {
  const {t}=useLocale();
  return <a className="skip-link" href="#content">{t("შინაარსზე გადასვლა","Skip to content")}</a>;
}

export function LanguageSwitch({onChange}: {onChange?: (locale: Locale) => void}) {
  const {locale, setLocale, t} = useLocale();
  return <div className="language-control" role="group" aria-label={t("ინტერფეისის ენა", "Interface language")}>
    {([['ka','ქართული'],['en','English']] as const).map(([value,label])=><button key={value} type="button" lang={value}
      aria-label={label} title={label} aria-pressed={locale===value} onClick={()=>{setLocale(value);onChange?.(value);}}><span aria-hidden="true">{value==="ka"?"ქარ":"EN"}</span></button>)}
  </div>;
}
