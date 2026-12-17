"use client";

import Link from "next/link";
import { FormEvent, useRef, useState } from "react";
import { apiUrl, request } from "@/lib/api";
import { useLocale } from "@/lib/locale";
import { Account, ProductConfiguration } from "@/lib/platform";
import { interfaceError } from "@/lib/translations";
import { Button, Field, Notice } from "./ui";
import { PasswordField } from "./PasswordField";

export function AuthPanel({configuration, onAccount, initialMode="login"}: {configuration: ProductConfiguration | null; onAccount: (account: Account) => void; initialMode?: "login"|"register"}) {
  const {locale, t} = useLocale();
  const [mode, setMode] = useState<"login" | "register" | "recover">(initialMode);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(""), [message, setMessage] = useState("");
  const [invalid, setInvalid] = useState<Record<string, string>>({});
  const formRef = useRef<HTMLFormElement>(null);
  function changeMode(next: typeof mode) {setMode(next); setError(""); setMessage(""); setInvalid({});}
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget, data = new FormData(form);
    const email = String(data.get("email") || "").trim(), password = String(data.get("password") || "");
    const errors: Record<string, string> = {};
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) errors.email = t("შეიყვანეთ ელფოსტის სწორი მისამართი.", "Enter a valid email address.");
    if (mode !== "recover" && password.length < 10) errors.password = t("პაროლი მინიმუმ 10 სიმბოლოს უნდა შეიცავდეს.", "Use at least 10 characters for your password.");
    if (mode === "register" && password !== String(data.get("password_confirmation")||"")) errors.password_confirmation=t("პაროლები არ ემთხვევა.","Passwords do not match.");
    setInvalid(errors); setError(""); setMessage("");
    if (Object.keys(errors).length) {form.querySelector<HTMLInputElement>(`[name="${Object.keys(errors)[0]}"]`)?.focus(); return;}
    setBusy(true);
    try {
      if (mode === "recover") {
        await request("/api/account/forgot-password", {method: "POST", body: JSON.stringify({email})});
        setMessage(t("თუ ანგარიში არსებობს, აღდგენის ბმული გასაგზავნად მომზადებულია. შეამოწმეთ ელფოსტა.", "If this account exists, a reset email has been queued. Check your inbox."));
      } else {
        const account = await request<Account>(`/api/account/${mode}`, {method: "POST", body: JSON.stringify({email, password, locale,...(mode==="register"?{password_confirmation:String(data.get("password_confirmation"))}:{})})});
        if (account.locale !== locale) await request("/api/me/locale", {method: "POST", body: JSON.stringify({locale})}).catch(() => {});
        onAccount({...account, locale});
      }
    } catch (e) {setError(interfaceError(e, locale));} finally {setBusy(false);}
  }
  return <section className="auth-panel surface">
    <h1>{mode === "register" ? t("შექმენით თქვენი ანგარიში", "Create your account") : mode === "recover" ? t("აღადგინეთ პაროლი", "Reset your password") : t("კეთილი იყოს თქვენი დაბრუნება", "Welcome back")}</h1>
    <p>{t("შეინახეთ სასურველი პირობები და დაუბრუნდით თქვენთვის საინტერესო შესაძლებლობებს.", "Save your preferences and return to the opportunities that interest you.")}</p>
    <form ref={formRef} className="stack" noValidate onSubmit={submit} aria-busy={busy}>
      <Field label={t("ელფოსტა", "Email")} error={invalid.email}><input name="email" type="email" autoComplete="email" spellCheck={false} required maxLength={254} placeholder={t("მაგ. name@example.com…", "e.g. name@example.com…")} /></Field>
      {mode !== "recover" && <PasswordField label={t("პაროლი","Password")} name="password" error={invalid.password} required minLength={10} maxLength={128}
        autoComplete={mode==="register"?"new-password":"current-password"} hint={mode==="register"?t("10–128 სიმბოლო. პაროლის მენეჯერის გამოყენება შეგიძლიათ.","10–128 characters. Password managers are welcome."):undefined}/>}
      {mode === "register" && <PasswordField label={t("გაიმეორეთ პაროლი","Confirm password")} name="password_confirmation" autoComplete="new-password" required minLength={10} maxLength={128} error={invalid.password_confirmation}/>}
      {mode === "login" && <div className="auth-helpers"><Button small variant="ghost" onClick={() => changeMode("recover")}>{t("დაგავიწყდათ პაროლი?", "Forgot password?")}</Button></div>}
      {error && <Notice error>{error}</Notice>}{message && <Notice success>{message}</Notice>}
      <Button type="submit" variant="primary" busy={busy}>{busy ? t("მუშავდება…", "Working…") : mode === "recover" ? t("აღდგენის ბმულის მოთხოვნა", "Request reset link") : mode === "register" ? t("ანგარიშის შექმნა", "Create account") : t("შესვლა", "Sign in")}</Button>
    </form>
    {mode === "recover" ? <Button variant="ghost" onClick={() => changeMode("login")}>{t("შესვლაზე დაბრუნება", "Back to sign in")}</Button> : configuration?.google_login ? <a className="button-link button-secondary" href={apiUrl("/api/account/google/start")}>{t("Google-ით გაგრძელება", "Continue with Google")}</a> : null}
    {mode!=="recover"&&<p className="auth-switch">{mode==="login"?t("ჯერ არ გაქვთ ანგარიში?","New to CareerCards?"):t("უკვე გაქვთ ანგარიში?","Already have an account?")} <Link href={mode==="login"?"/register":"/login"}>{mode==="login"?t("რეგისტრაცია","Register"):t("შესვლა","Sign in")}</Link></p>}
    <p className="note auth-note">{t("საჯარო შესაძლებლობებისა და ხუთი ბარათის ნახვა ანგარიშის გარეშეც შეგიძლიათ.", "You can browse public opportunities and the five-card journey without an account.")} <Link href="/privacy">{t("მონაცემები და კონფიდენციალურობა", "Data & privacy")}</Link></p>
  </section>;
}
