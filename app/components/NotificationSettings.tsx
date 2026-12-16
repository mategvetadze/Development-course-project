"use client";

import { useEffect, useMemo, useState } from "react";
import { request } from "@/lib/api";
import { useLocale } from "@/lib/locale";
import { Account, NotificationPreferences, ProductConfiguration } from "@/lib/platform";
import { interfaceError } from "@/lib/translations";
import { Button, Choice, Field, Icon, Notice, useUnsavedChanges } from "./ui";

export function NotificationSettings({account, configuration, onAccount, onDirtyChange, onProfile, onAccountSettings}: {
  account: Account; configuration: ProductConfiguration | null; onAccount: (user: Account) => void;
  onDirtyChange?: (dirty: boolean) => void; onProfile: () => void; onAccountSettings: () => void;
}) {
  const {locale, t} = useLocale();
  const initial = useMemo(() => account.notification_preferences, [account.notification_preferences]);
  const [draft, setDraft] = useState<NotificationPreferences>({...initial});
  const [busy, setBusy] = useState(false), [error, setError] = useState(""), [saved, setSaved] = useState(false);
  const dirty = JSON.stringify(draft) !== JSON.stringify(initial);
  const enabled = !draft.paused;
  const savedEnabled = !initial.paused && (initial.inbox || initial.email);
  useUnsavedChanges(dirty);
  useEffect(() => {onDirtyChange?.(dirty); return () => onDirtyChange?.(false);}, [dirty, onDirtyChange]);
  function update<K extends keyof NotificationPreferences>(key: K, value: NotificationPreferences[K]) {setDraft(old => ({...old, [key]: value})); setSaved(false);}
  const thresholdOptions = [[25,t("ფართო არჩევანი", "Broader matches")],[55,t("დაბალანსებული არჩევანი", "Balanced matches")],[75,t("მხოლოდ მაღალი შესაბამისობა", "Highly targeted matches")]] as const;
  const hour = (value: number) => `${String(value).padStart(2,"0")}:00`;
  return <form className="notification-form" onSubmit={async event => {
    event.preventDefault(); setError(""); setSaved(false);
    if (!draft.paused && !draft.inbox && !draft.email) {setError(t("აირჩიეთ მინიმუმ ერთი მიღების არხი ან გამორთეთ ავტომატური შეტყობინებები.", "Choose at least one delivery channel, or turn automatic notifications off.")); event.currentTarget.querySelector<HTMLInputElement>('input[name="inbox"]')?.focus(); return;}
    setBusy(true);
    try {
      const result = await request<{account: Account}>("/api/me/notifications/preferences", {method: "POST", body: JSON.stringify(draft)});
      const updated = result.account || await request<Account>("/api/me");
      onAccount(updated); setDraft({...updated.notification_preferences}); setSaved(true); onDirtyChange?.(false);
    } catch (e) {setError(interfaceError(e, locale));} finally {setBusy(false);}
  }}>
    <div className="form-intro"><p>{t("ეს არჩევანი მომავალ შესაბამისობებს ეხება. მიმდინარე შესაძლებლობების ძიება მთავარ გვერდზე დამოუკიდებლად მუშაობს.", "These preferences apply to future matches. Finding opportunities now is a separate action on the main page.")}</p>
      <div className="save-status" role="status"><Icon name={savedEnabled ? "check" : "info"} />{savedEnabled ? t("შენახული არჩევანი: ჩართულია", "Saved preference: enabled") : t("შენახული არჩევანი: გამორთულია", "Saved preference: disabled")}{dirty && <span>{t(" · ცვლილებები შესანახია", " · Changes not saved")}</span>}</div>
    </div>
    {!account.onboarding_complete && <Notice>{t("შეტყობინებების არჩევანის შენახვა ახლაც შეგიძლიათ. შესაბამისობების მისაღებად ჯერ პროფილიც შეავსეთ.", "You can save notification preferences now. Complete your profile before receiving personal matches.")} <Button small onClick={onProfile}>{t("პროფილის შევსება", "Complete profile")}</Button></Notice>}
    <Choice type="checkbox" name="automatic_notifications" label={t("ავტომატური შეტყობინებები", "Automatic notifications")} description={t("ახალი შესაბამისობის აღმოჩენისას არჩეული სიხშირით შეგატყობინებთ. არჩევანი ძალაში შენახვის შემდეგ შევა.", "Receive new matches at your chosen frequency. Changes take effect after saving.")} checked={enabled} onChange={e => {setDraft(old => ({...old, paused: !e.target.checked, inbox: e.target.checked && !old.inbox && !old.email ? true : old.inbox})); setSaved(false);}} />
    <fieldset className="form-section" disabled={!enabled || busy}><legend>{t("როდის გსურთ მიღება?", "When would you like updates?")}</legend><p className="selection-hint">{t("აირჩიეთ ერთი სიხშირე", "Choose one frequency")}</p><div className="choice-grid">
      <Choice type="radio" name="cadence" value="instant" label={t("აღმოჩენისთანავე", "As soon as a match is found")} description={t("გაცნობებთ მას შემდეგ, რაც ახალ შესაბამის შესაძლებლობას აღმოვაჩენთ. მშვიდი საათები გათვალისწინებულია.", "Receive an update after a new suitable opportunity is discovered. Quiet hours still apply.")} checked={draft.cadence === "instant"} onChange={() => update("cadence","instant")} />
      <Choice type="radio" name="cadence" value="daily" label={t("დღეში ერთხელ", "Once per day")} description={t("ახალი შესაბამისობები ერთ კრებულად, 09:00-ზე თბილისის დროით, ან მშვიდი საათების დასრულების შემდეგ.", "New matches in one daily update at 09:00 Tbilisi time, or after your quiet hours end.")} checked={draft.cadence === "daily"} onChange={() => update("cadence","daily")} />
      <Choice type="radio" name="cadence" value="digest" label={t("კვირაში ერთხელ", "Once per week")} description={t("ორშაბათის კრებული, 09:00-ზე თბილისის დროით, ან მშვიდი საათების დასრულების შემდეგ.", "A Monday update at 09:00 Tbilisi time, or after your quiet hours end.")} checked={draft.cadence === "digest"} onChange={() => update("cadence","digest")} />
    </div></fieldset>
    <fieldset className="form-section" disabled={!enabled || busy}><legend>{t("სად გსურთ მიღება?", "Where would you like updates?")}</legend><p className="selection-hint">{t("შეგიძლიათ ორივე არხი აირჩიოთ", "You can choose both channels")}</p><div className="choice-grid two">
      <Choice type="checkbox" name="inbox" label={t("აპის შიგნით", "In the app")} description={t("შეტყობინებები თქვენს ანგარიშში გამოჩნდება.", "Updates appear in your account inbox.")} checked={draft.inbox} onChange={e => update("inbox",e.target.checked)} />
      <Choice type="checkbox" name="email" label={t("ელფოსტით", "By email")} description={account.email_verified ? account.email : t("ჯერ დაადასტურეთ ელფოსტა.", "Verify your email first.")} disabled={!account.email_verified} checked={draft.email} onChange={e => update("email",e.target.checked)} />
    </div>{!account.email_verified && <Button small onClick={onAccountSettings}>{t("ელფოსტის დადასტურება", "Verify email")}</Button>}</fieldset>
    <details className="form-section advanced"><summary>{t("მშვიდი საათები და დამატებითი არჩევანი", "Quiet hours & more preferences")}</summary><fieldset className="stack" disabled={!enabled || busy}><legend className="sr-only">{t("დამატებითი არჩევანი", "Additional preferences")}</legend><p className="note">{t("მშვიდ საათებში ახალი შეტყობინება გადაიდება. ერთი და იგივე შესაძლებლობა განმეორებით არ გამოიგზავნება.", "New notifications wait until quiet hours end. The same opportunity is not sent repeatedly.")}</p><div className="form-grid">
      <Field label={t("მშვიდი საათების დასაწყისი", "Quiet hours start")} hint={t("თბილისის დროით", "Tbilisi time")}><input type="time" name="quiet_start" step={3600} required value={hour(draft.quiet_start)} onChange={e => {if (e.target.value) update("quiet_start",Number(e.target.value.split(":")[0]));}} /></Field>
      <Field label={t("მშვიდი საათების დასასრული", "Quiet hours end")} hint={t("ერთნაირი დრო ნიშნავს, რომ შეზღუდვა გამორთულია.", "The same start and end disables quiet hours.")}><input type="time" name="quiet_end" step={3600} required value={hour(draft.quiet_end)} onChange={e => {if (e.target.value) update("quiet_end",Number(e.target.value.split(":")[0]));}} /></Field>
      <Field label={t("დღეში მაქსიმუმ შესაძლებლობები", "Maximum opportunities per day")}><input type="number" name="max_per_day" min={1} max={10} required value={draft.max_per_day} onChange={e => update("max_per_day",Number(e.target.value))} /></Field>
      <Field label={t("შესაბამისობის სიზუსტე", "Match selectivity")}><select name="threshold" value={draft.threshold} onChange={e => update("threshold",Number(e.target.value))}>{!thresholdOptions.some(([value]) => value === draft.threshold) && <option value={draft.threshold}>{t("ადრე შენახული სიზუსტე", "Previously saved selectivity")}</option>}{thresholdOptions.map(([value,label]) => <option key={value} value={value}>{label}</option>)}</select></Field>
    </div></fieldset></details>
    {configuration && !configuration.automation?.recently_active && <Notice>{t("ბოლო ავტომატური შემოწმება ჯერ ვერ დასტურდება. არჩევანი შეინახება, თუმცა მომავალი შეტყობინების დროული მიღება ამ ეტაპზე ვერ დასტურდება.", "A recent automatic check is not confirmed. Your preferences can be saved, but timely future notifications are not currently verified.")}</Notice>}
    {configuration && !configuration.email.configured && <p className="note">{t("ელფოსტით გაგზავნა ამჟამად მიუწვდომელია. აპის შიდა არხი ცალკე არჩევანია.", "Email delivery is currently unavailable. In-app updates are a separate channel.")}</p>}
    {error && <Notice error>{error}</Notice>}{saved && <Notice success>{t("შეტყობინებების არჩევანი შენახულია.", "Notification preferences saved.")}</Notice>}
    <div className="form-save-bar"><span className="note">{t("გამოსართავად მოხსენით მონიშვნა და შეინახეთ.", "To disable updates, turn the option off and save.")}</span><Button type="submit" variant="primary" busy={busy}>{busy ? t("ინახება…", "Saving…") : t("შეტყობინებების არჩევანის შენახვა", "Save notification preferences")}</Button></div>
  </form>;
}
