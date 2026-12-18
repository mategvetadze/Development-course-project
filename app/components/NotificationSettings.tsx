"use client";

import { useEffect, useMemo, useState } from "react";
import { request } from "@/lib/api";
import { useLocale } from "@/lib/locale";
import { Account, NotificationPreferences, ProductConfiguration } from "@/lib/platform";
import { interfaceError } from "@/lib/translations";
import { Button, Choice, Field, Icon, Notice, useUnsavedChanges } from "./ui";

export function NotificationSettings({account, configuration, onAccount, onDirtyChange, onProfile}: {
  account: Account; configuration: ProductConfiguration | null; onAccount: (user: Account) => void;
  onDirtyChange?: (dirty: boolean) => void; onProfile: () => void; onAccountSettings: () => void;
}) {
  const {locale, t} = useLocale();
  const initial = useMemo(() => account.notification_preferences, [account.notification_preferences]);
  const [draft, setDraft] = useState<NotificationPreferences>({...initial});
  const [busy, setBusy] = useState(false), [error, setError] = useState(""), [saved, setSaved] = useState(false);
  const [verification,setVerification]=useState(""),[verifying,setVerifying]=useState(false);
  const zones=Array.from(new Set([draft.timezone||"Asia/Tbilisi","Asia/Tbilisi",...((Intl as typeof Intl & {supportedValuesOf?:(key:string)=>string[]}).supportedValuesOf?.("timeZone")||["UTC","Europe/London","Europe/Berlin","America/New_York"])]));
  const dirty = JSON.stringify(draft) !== JSON.stringify(initial);
  const enabled = !draft.paused;
  const emailAvailable=!!configuration?.email.configured;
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
    {!account.onboarding_complete && <Notice>{t("შეტყობინებების არჩევანის შენახვა ახლაც შეგიძლიათ. შესაბამისობების მისაღებად ჯერ პროფილიც შეავსეთ.", "You can save notification preferences now. Complete your profile before receiving personal matches.")} <Button small onClick={onProfile}>{t("პროფილის შევსება", "Complete profile")}</Button></Notice>}
    <Choice type="checkbox" role="switch" name="automatic_notifications" disabled={busy} label={t("ავტომატური შეტყობინებები", "Automatic notifications")} description={enabled?t("ჩართულია · ცვლილება ძალაში შენახვის შემდეგ შევა.","On · Changes take effect after saving."):t("გამორთულია · ხელით ძიება ისევ შეგიძლიათ.","Off · You can still search for jobs.")} checked={enabled} onChange={e => {setDraft(old => ({...old, paused: !e.target.checked, inbox: e.target.checked && !old.inbox && !old.email ? true : old.inbox})); setSaved(false);}} />
    <div hidden={!enabled}>
    <fieldset className="form-section" disabled={!enabled || busy}><legend>{t("როდის გსურთ მიღება?", "When would you like updates?")}</legend><div className="choice-grid">
      <Choice type="radio" name="cadence" value="instant" label={t("აღმოჩენისთანავე", "As soon as a match is found")}  checked={draft.cadence === "instant"} onChange={() => update("cadence","instant")} />
      <Choice type="radio" name="cadence" value="daily" label={t("დღეში ერთხელ", "Once per day")}  checked={draft.cadence === "daily"} onChange={() => update("cadence","daily")} />
      {draft.cadence==="digest"&&<Choice type="radio" name="cadence" value="digest" label={t("კვირაში ერთხელ — არსებული არჩევანი", "Once per week — saved preference")} checked onChange={() => update("cadence","digest")} />}
    </div>{draft.cadence!=="instant"&&<div className="form-grid section-seam"><Field label={t("მიღების დრო","Delivery time")}><input name="daily_time" type="time" required value={draft.daily_time||"09:00"} onChange={e=>update("daily_time",e.target.value)}/></Field><Field label={t("დროის სარტყელი","Time zone")}><select name="timezone" value={draft.timezone||"Asia/Tbilisi"} onChange={e=>update("timezone",e.target.value)}>{zones.map(zone=><option key={zone} value={zone}>{zone==="Asia/Tbilisi"?t("თბილისი (Asia/Tbilisi)","Tbilisi (Asia/Tbilisi)"):zone.replaceAll("_"," ")}</option>)}</select></Field></div>}</fieldset>
    <fieldset className="form-section" disabled={!enabled || busy}><legend>{t("სად გსურთ მიღება?", "Where would you like updates?")}</legend><p className="selection-hint">{t("შეგიძლიათ ორივე არხი აირჩიოთ", "You can choose both channels")}</p><div className="choice-grid two">
      <Choice type="checkbox" name="inbox" label={t("აპის შიგნით", "In the app")} description={t("შეტყობინებები თქვენს ანგარიშში გამოჩნდება.", "Updates appear in your account inbox.")} checked={draft.inbox} onChange={e => update("inbox",e.target.checked)} />
      <Choice type="checkbox" name="email" label={t("ელფოსტით", "By email")} description={!emailAvailable?t("გაგზავნა ამჟამად მიუწვდომელია.","Email delivery is currently unavailable."):account.email_verified ? account.email : t("ჯერ დაადასტურეთ ელფოსტა.", "Verify your email first.")} disabled={!draft.email&&(!account.email_verified||!emailAvailable)} checked={draft.email} onChange={e => update("email",e.target.checked)} />
    </div>{!account.email_verified && emailAvailable && <><p className="note">{t("ელფოსტით შეტყობინებებისთვის მისამართი დაადასტურეთ.","Verify your address to receive email notifications.")}</p><Button small busy={verifying} disabled={!emailAvailable} onClick={async()=>{setVerifying(true);setError("");try{const result=await request<{queued?:boolean}>("/api/me/verify-email",{method:"POST"});setVerification(result.queued?t("დადასტურების ბმული გაგზავნის რიგშია. შეამოწმეთ ელფოსტა.","A verification link is queued. Check your email."):t("დადასტურების მოთხოვნა მოლოდინშია. შეამოწმეთ ელფოსტა.","A verification request is pending. Check your email."));}catch(e){setError(interfaceError(e,locale));}finally{setVerifying(false);}}}>{t("ელფოსტის დადასტურება", "Verify email")}</Button><Button small className="icon-button" variant="ghost" busy={verifying} aria-label={t("დადასტურების სტატუსის შემოწმება","Check verification status")} title={t("დადასტურების სტატუსის შემოწმება","Check verification status")} onClick={async()=>{setVerifying(true);setError("");try{const updated=await request<Account>("/api/me");onAccount(updated);setVerification(updated.email_verified?t("ელფოსტა დადასტურებულია.","Email verified."):t("მისამართი ჯერ არ დადასტურებულა. გამოიყენეთ მიღებული ბმული.","Your address is not verified yet. Use the link in your email."));}catch(e){setError(interfaceError(e,locale));}finally{setVerifying(false);}}}><Icon name="refresh"/></Button></>}{account.email_verified&&<p className="note">{t("ელფოსტა დადასტურებულია.","Email verified.")}</p>}</fieldset>
    <details className="form-section advanced"><summary>{t("მშვიდი საათები და დამატებითი არჩევანი", "Quiet hours & more preferences")}</summary><fieldset className="stack" disabled={!enabled || busy}><legend className="sr-only">{t("დამატებითი არჩევანი", "Additional preferences")}</legend><p className="note">{t("მშვიდ საათებში ახალი შეტყობინება გადაიდება. ერთი და იგივე შესაძლებლობა განმეორებით არ გამოიგზავნება.", "New notifications wait until quiet hours end. The same opportunity is not sent repeatedly.")}</p><div className="form-grid">
      <Field label={t("მშვიდი საათების დასაწყისი", "Quiet hours start")} hint={draft.timezone||"Asia/Tbilisi"}><input type="time" name="quiet_start" step={3600} required value={hour(draft.quiet_start)} onChange={e => {if (e.target.value) update("quiet_start",Number(e.target.value.split(":")[0]));}} /></Field>
      {draft.cadence==="instant"&&<Field label={t("დროის სარტყელი","Time zone")}><select name="timezone" value={draft.timezone||"Asia/Tbilisi"} onChange={event=>update("timezone",event.target.value)}>{zones.map(zone=><option key={zone} value={zone}>{zone.replaceAll("_"," ")}</option>)}</select></Field>}
      <Field label={t("მშვიდი საათების დასასრული", "Quiet hours end")} hint={t("ერთნაირი დრო ნიშნავს, რომ შეზღუდვა გამორთულია.", "The same start and end disables quiet hours.")}><input type="time" name="quiet_end" step={3600} required value={hour(draft.quiet_end)} onChange={e => {if (e.target.value) update("quiet_end",Number(e.target.value.split(":")[0]));}} /></Field>
      <Field label={t("დღეში მაქსიმუმ შესაძლებლობები", "Maximum opportunities per day")}><input type="number" name="max_per_day" min={1} max={10} required value={draft.max_per_day} onChange={e => update("max_per_day",Number(e.target.value))} /></Field>
      <Field label={t("შესაბამისობის სიზუსტე", "Match selectivity")}><select name="threshold" value={draft.threshold} onChange={e => update("threshold",Number(e.target.value))}>{!thresholdOptions.some(([value]) => value === draft.threshold) && <option value={draft.threshold}>{t("ადრე შენახული სიზუსტე", "Previously saved selectivity")}</option>}{thresholdOptions.map(([value,label]) => <option key={value} value={value}>{label}</option>)}</select></Field>
    </div></fieldset></details>
    </div>
    {enabled && configuration && !configuration.automation?.recently_active && <p className="note" role="status">{t("ბოლო ავტომატური შემოწმება არ დაფიქსირებულა. შეტყობინებები შეიძლება დაგვიანდეს.","No recent automatic check is recorded. Notifications may be delayed.")}</p>}
    {!configuration&&<p className="note">{t("გაგზავნის სერვისის მდგომარეობა ვერ დასტურდება. შენახული არჩევანი მიღების გარანტიას არ ნიშნავს.","Delivery service status is not confirmed. Saved preferences do not guarantee delivery.")}</p>}
    {verification&&<Notice>{verification}</Notice>}
    {error && <Notice error>{error}</Notice>}
    <div className="form-save-bar"><span className="note" role="status" aria-atomic="true">{saved?t("შეტყობინებების არჩევანი შენახულია.","Notification preferences saved."):dirty?t("ცვლილებები ჯერ არ არის შენახული.","Changes not saved yet."):""}</span><Button type="submit" variant="primary" busy={busy}>{busy ? t("ინახება…", "Saving…") : t("ცვლილებების შენახვა", "Save changes")}</Button></div>
  </form>;
}
