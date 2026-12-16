"use client";

import { FormEvent, useEffect, useMemo, useRef, useState } from "react";
import { request } from "@/lib/api";
import { useLocale } from "@/lib/locale";
import { Account, Category, categoryLabel, Preferences, splitLabels, workplaceLabel } from "@/lib/platform";
import { interfaceError } from "@/lib/translations";
import { Button, Choice, Field, Icon, Notice, useUnsavedChanges } from "./ui";

const CITIES = ["ქუთაისი", "თბილისი", "ბათუმი"];
const cityEnglish: Record<string, string> = {"ქუთაისი": "Kutaisi", "თბილისი": "Tbilisi", "ბათუმი": "Batumi"};
type Draft = Omit<Preferences, "skills" | "languages" | "preferred_employers" | "interests" | "experience_years" | "salary_min_gel"> & {
  skills: string; languages: string; preferred_employers: string; interests: string;
  experience_years: string; salary_min_gel: string; other_cities: string;
};
function draftOf(p: Preferences): Draft {
  return {...p, skills: p.skills.join(", "), languages: p.languages.join(", "), preferred_employers: p.preferred_employers.join(", "),
    interests: p.interests.join(", "), experience_years: String(p.experience_years), salary_min_gel: p.salary_min_gel === null ? "" : String(p.salary_min_gel),
    cities: p.cities.filter(c => CITIES.includes(c)), other_cities: p.cities.filter(c => !CITIES.includes(c)).join(", ")};
}

export function ProfileForm({account, onAccount, onDirtyChange, onFind}: {
  account: Account; onAccount: (user: Account) => void; onDirtyChange?: (dirty: boolean) => void; onFind: () => void;
}) {
  const {locale, t} = useLocale();
  const initial = useMemo(() => draftOf(account.preferences), [account.preferences]);
  const [draft, setDraft] = useState<Draft>(initial), [busy, setBusy] = useState(false);
  const [error, setError] = useState(""), [saved, setSaved] = useState(false), [invalid, setInvalid] = useState<Record<string, string>>({});
  const formRef = useRef<HTMLFormElement>(null);
  const dirty = JSON.stringify(draft) !== JSON.stringify(initial);
  useUnsavedChanges(dirty);
  useEffect(() => {onDirtyChange?.(dirty); return () => onDirtyChange?.(false);}, [dirty, onDirtyChange]);
  function update<K extends keyof Draft>(key: K, value: Draft[K]) {setDraft(old => ({...old, [key]: value})); setSaved(false); setInvalid(old => ({...old, [key]: ""}));}
  function toggle(key: "cities" | "workplaces" | "categories" | "hard_constraints", value: string) {
    const list = draft[key] as string[];
    update(key, (list.includes(value) ? list.filter(v => v !== value) : [...list, value]) as Draft[typeof key]);
  }
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError(""); setSaved(false);
    const errors: Record<string, string> = {};
    if (!draft.categories.length) errors.categories = t("აირჩიეთ მინიმუმ ერთი კატეგორია.", "Choose at least one category.");
    if (!Number.isFinite(Number(draft.experience_years)) || Number(draft.experience_years) < 0 || Number(draft.experience_years) > 60) errors.experience_years = t("გამოცდილება მიუთითეთ 0-დან 60 წლამდე.", "Enter experience between 0 and 60 years.");
    if (draft.salary_min_gel && (!Number.isInteger(Number(draft.salary_min_gel)) || Number(draft.salary_min_gel) < 0 || Number(draft.salary_min_gel) > 1000000)) errors.salary_min_gel = t("მიუთითეთ დადებითი მთელი თანხა ან დატოვეთ ცარიელი.", "Enter a non-negative whole amount, or leave it blank.");
    for (const [key, max] of [["skills",30],["languages",10],["preferred_employers",20],["interests",20]] as const) {
      const values = splitLabels(draft[key]);
      if (values.length > max || values.some(v => v.length > 120 || /https?:\/\/|[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}/.test(v))) errors[key] = t(`გამოიყენეთ მაქსიმუმ ${max} მოკლე ჩანაწერი, ბმულებისა და ელფოსტის გარეშე.`, `Use up to ${max} short labels without links or email addresses.`);
    }
    setInvalid(errors);
    if (Object.keys(errors).length) {formRef.current?.querySelector<HTMLInputElement>(`[name="${Object.keys(errors)[0]}"]`)?.focus(); return;}
    const preferences: Preferences = {...account.preferences, ...draft, experience_years: Number(draft.experience_years), salary_min_gel: draft.salary_min_gel === "" ? null : Number(draft.salary_min_gel),
      skills: splitLabels(draft.skills), languages: splitLabels(draft.languages), preferred_employers: splitLabels(draft.preferred_employers), interests: splitLabels(draft.interests),
      cities: Array.from(new Set([...draft.cities, ...splitLabels(draft.other_cities)]))};
    // The other-city editor is presentation-only; never send a new API field.
    delete (preferences as Preferences & {other_cities?: string}).other_cities;
    setBusy(true);
    try {
      const user = await request<Account>("/api/me/preferences", {method: "POST", body: JSON.stringify({context_version: account.context_version, preferences})});
      onAccount(user); setDraft(draftOf(user.preferences)); setSaved(true); onDirtyChange?.(false);
    } catch (e) {setError(interfaceError(e, locale));} finally {setBusy(false);}
  }
  const constraints = [["city",t("ქალაქი","City")],["workplace",t("ფორმატი","Work format")],["schedule",t("განრიგი","Schedule")],["experience",t("გამოცდილება","Experience")],["salary",t("ანაზღაურება","Salary")],["language",t("ენა","Language")],["student",t("სტუდენტების დაშვება","Student eligibility")]];
  return <form ref={formRef} className="profile-form" noValidate onSubmit={save} aria-busy={busy}>
    <div className="form-intro"><p>{t("აირჩიეთ პირობები ერთხელ — შემდეგ ძიება მათ გამოიყენებს. შეცვლა ნებისმიერ დროს შეგიძლიათ.", "Set your preferences once. Searches will reuse them, and you can update them anytime.")}</p>
      <p className="note">{t("აუცილებელია მინიმუმ ერთი კატეგორია. დანარჩენი ინფორმაცია სურვილისამებრ შეავსეთ.", "At least one opportunity category is required. Everything else is optional.")}</p>
      <div className={`save-status ${dirty ? "is-dirty" : ""}`} role="status"><Icon name={dirty ? "info" : "check"} />{dirty ? t("შეუნახავი ცვლილებები", "Unsaved changes") : account.onboarding_complete ? t("შენახული პროფილი", "Saved profile") : t("პროფილი ჯერ არ არის შენახული", "Profile not saved yet")}</div>
    </div>
    <section className="form-section" aria-labelledby="profile-background"><div className="section-heading"><h2 id="profile-background">{t("თქვენი გამოცდილება", "Your background")}</h2><p>{t("ეს ინფორმაცია შესაბამისი შესაძლებლობების შერჩევაში გვეხმარება.", "This helps us find opportunities suited to your experience.")}</p></div>
      <fieldset><legend>{t("რომელი სტატუსი შეგესაბამებათ?", "Which status describes you?")}</legend><p className="selection-hint">{t("აირჩიეთ ერთი ვარიანტი", "Choose one option")}</p><div className="choice-grid three">
        {([['student',t('სტუდენტი','Student')],['graduate',t('კურსდამთავრებული','Graduate')],['other',t('სხვა სტატუსი','Other')]] as const).map(([value,label]) => <Choice key={value} type="radio" name="student_status" value={value} label={label} checked={draft.student_status === value} onChange={() => update("student_status", value)} />)}
      </div></fieldset>
      <div className="form-grid"><Field label={t("სასწავლო ან პროფესიული მიმართულება", "Study or professional field")}><input name="study_field" autoComplete="off" maxLength={120} value={draft.study_field} onChange={e => update("study_field", e.target.value)} placeholder={t("მაგ. სამართალი ან დიზაინი…", "e.g. Law or design…")} /></Field>
        <Field label={t("გამოცდილება, წელი", "Experience, years")} error={invalid.experience_years} hint={t("ცარიელი ველი შეინახება როგორც 0 წელი.", "Leaving this blank saves 0 years of experience.")}><input name="experience_years" type="number" inputMode="decimal" min={0} max={60} step="0.5" value={draft.experience_years} onChange={e => update("experience_years", e.target.value)} /></Field>
        <Field label={t("უნარები", "Skills")} error={invalid.skills} hint={t("რამდენიმე უნარი გამოყავით მძიმით.", "Separate multiple skills with commas.")}><input name="skills" autoComplete="off" value={draft.skills} onChange={e => update("skills", e.target.value)} placeholder={t("მაგ. Excel, კვლევა…", "e.g. Excel, research…")} /></Field>
        <Field label={t("ენები", "Languages")} error={invalid.languages} hint={t("რამდენიმე ენა გამოყავით მძიმით.", "Separate multiple languages with commas.")}><input name="languages" autoComplete="off" value={draft.languages} onChange={e => update("languages", e.target.value)} placeholder={t("მაგ. ქართული, ინგლისური…", "e.g. Georgian, English…")} /></Field></div>
    </section>
    <section className="form-section" aria-labelledby="profile-work"><div className="section-heading"><h2 id="profile-work">{t("სად და როგორ გსურთ მუშაობა?", "Where & how would you like to work?")}</h2><p>{t("ცარიელი არჩევანი ნიშნავს, რომ ამ პირობით არ შეგზღუდავთ.", "Leave a preference empty to keep your options open.")}</p></div>
      <fieldset><legend>{t("სასურველი ქალაქები", "Preferred cities")}</legend><p className="selection-hint">{t("შეგიძლიათ რამდენიმე აირჩიოთ", "You can choose more than one")}</p><div className="choice-grid three">{CITIES.map(city => <Choice key={city} type="checkbox" name="cities" value={city} label={locale === "en" ? cityEnglish[city] : city} checked={draft.cities.includes(city)} onChange={() => toggle("cities", city)} />)}</div></fieldset>
      <Field label={t("სხვა ქალაქები", "Other cities")} hint={t("თუ რამდენიმეა, გამოყავით მძიმით.", "Separate additional cities with commas.")}><input name="other_cities" autoComplete="off" value={draft.other_cities} onChange={e => update("other_cities", e.target.value)} /></Field>
      <fieldset><legend>{t("სამუშაო ფორმატი", "Work format")}</legend><p className="selection-hint">{t("შეგიძლიათ რამდენიმე აირჩიოთ", "You can choose more than one")}</p><div className="choice-grid three">{(["remote","hybrid","onsite"] as const).map(value => <Choice key={value} type="checkbox" name="workplaces" value={value} label={workplaceLabel(value,locale)} checked={draft.workplaces.includes(value)} onChange={() => toggle("workplaces",value)} />)}</div></fieldset>
      <div className="form-grid"><Field label={t("სასურველი განრიგი", "Preferred schedule")}><input name="schedule" maxLength={200} autoComplete="off" value={draft.schedule} onChange={e => update("schedule",e.target.value)} placeholder={t("მაგ. ნახევარი განაკვეთი…", "e.g. Part-time…")} /></Field>
        <Field label={t("მინიმალური ანაზღაურება, GEL", "Minimum salary, GEL")} error={invalid.salary_min_gel} hint={t("დატოვეთ ცარიელი, თუ მინიმუმის მითითება არ გსურთ.", "Leave blank if you do not want to set a minimum.")}><input name="salary_min_gel" type="number" inputMode="numeric" min={0} max={1000000} value={draft.salary_min_gel} onChange={e => update("salary_min_gel", e.target.value)} /></Field></div>
    </section>
    <section className="form-section" aria-labelledby="profile-interests"><div className="section-heading"><h2 id="profile-interests">{t("რა შესაძლებლობებს ეძებთ?", "What opportunities are you looking for?")}</h2></div>
      <fieldset aria-describedby={invalid.categories ? "category-error" : undefined}><legend>{t("კატეგორიები — აუცილებელია", "Categories — required")}</legend><p className="selection-hint">{t("აირჩიეთ ერთი ან რამდენიმე", "Choose one or more")}</p><div className="choice-grid two">{(["job","internship","course","hackathon"] as Category[]).map(value => <Choice key={value} type="checkbox" name="categories" value={value} label={categoryLabel(value,locale)} checked={draft.categories.includes(value)} onChange={() => toggle("categories",value)} />)}</div>{invalid.categories && <p id="category-error" className="field-error" role="alert">{invalid.categories}</p>}</fieldset>
      <div className="form-grid"><Field label={t("სასურველი დამსაქმებლები", "Preferred employers")} error={invalid.preferred_employers} hint={t("რამდენიმე ორგანიზაცია გამოყავით მძიმით.", "Separate multiple organizations with commas.")}><input name="preferred_employers" autoComplete="off" value={draft.preferred_employers} onChange={e => update("preferred_employers",e.target.value)} /></Field>
        <Field label={t("კურსებისა და ჰაკათონების თემები", "Course & hackathon interests")} error={invalid.interests} hint={t("გამოყავით მძიმით. ეს კატეგორიები მხოლოდ თქვენი არჩევანით დაემატება.", "Separate topics with commas. These categories are included only when selected.")}><input name="interests" autoComplete="off" value={draft.interests} onChange={e => update("interests",e.target.value)} /></Field></div>
    </section>
    <details className="form-section advanced"><summary>{t("აუცილებელი პირობები და პერსონალიზაცია", "Required conditions & personalization")}</summary><div className="stack">
      <fieldset><legend>{t("რომელი პირობებია აუცილებელი?", "Which preferences are requirements?")}</legend><p className="note">{t("შესაბამისობის არქონა ასეთ პირობასთან შედეგს გამორიცხავს. წყაროში უცნობი ფაქტი ცალკე აღინიშნება.", "A known mismatch with a requirement excludes a result. Missing source information is identified separately.")}</p><div className="choice-grid two">{constraints.map(([value,label]) => <Choice key={value} type="checkbox" name="hard_constraints" value={value} label={label} checked={draft.hard_constraints.includes(value)} onChange={() => toggle("hard_constraints",value)} />)}</div></fieldset>
      <Choice type="checkbox" name="exploration" label={t("ახალი მიმართულებების აღმოჩენა", "Discover new directions")} description={t("არჩეულ კატეგორიებში ზოგჯერ ახალი ტიპის შესაძლებლობაც გამოჩნდება.", "Occasionally include something different within your selected categories.")} checked={draft.exploration} onChange={e => update("exploration",e.target.checked)} />
      <Choice type="checkbox" name="ai_personalization" label={t("AI ახსნის ჩართვა — სურვილისამებრ", "Enable AI explanations — optional")} description={t("Google Gemini-ს გაეგზავნება შესაბამისობისთვის საჭირო პროფილის მცირე ნაწილი და მოკლე უკუკავშირი, ელფოსტის გარეშე. Free tier-ზე Google-მა ეს მონაცემები შეიძლება პროდუქტების გასაუმჯობესებლად გამოიყენოს. ძირითადი ძიება ამ არჩევანის გარეშეც მუშაობს.", "Google Gemini receives limited matching preferences and brief feedback, without your email. On the free tier, Google may use this data to improve products. Basic matching works without this option.")} checked={draft.ai_personalization} onChange={e => update("ai_personalization",e.target.checked)} />
    </div></details>
    {error && <Notice error>{error}</Notice>}{saved && <Notice success>{t("პროფილი შენახულია. შემდეგი ძიება ამ პირობებს გამოიყენებს.", "Profile saved. Your next search will use these preferences.")}</Notice>}
    <div className="form-save-bar"><span className="note">{dirty ? t("ცვლილებების გამოყენებამდე შეინახეთ პროფილი.", "Save your changes before using them in a search.") : t("შენახულ პირობებს ნებისმიერ დროს შეცვლით.", "You can update your saved preferences anytime.")}</span><div className="actions"><Button type="submit" variant="primary" busy={busy}>{busy ? t("ინახება…", "Saving…") : t("პროფილის შენახვა", "Save profile")}</Button>{account.onboarding_complete && !dirty && <Button onClick={onFind}>{t("ძიებაზე გადასვლა", "Go to search")}</Button>}</div></div>
  </form>;
}
