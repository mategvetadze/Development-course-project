"use client";

import { useState } from "react";
import { apiUrl, request } from "@/lib/api";
import { useLocale } from "@/lib/locale";
import { Account, ProductConfiguration } from "@/lib/platform";
import { interfaceError } from "@/lib/translations";
import { AuthPanel } from "./AuthPanel";
import { Button, Field, Icon, Modal, Notice } from "./ui";

export function AccountPanel({account, configuration, onAccount}: {
  account: Account | null; configuration: ProductConfiguration | null; onAccount: (account: Account | null) => void;
}) {
  const {locale, t, serviceText} = useLocale();
  const [busy, setBusy] = useState(false), [error, setError] = useState(""), [message, setMessage] = useState("");
  const [confirm, setConfirm] = useState<"delete" | "reset-profile" | null>(null), [confirmation, setConfirmation] = useState("");
  async function perform(action: () => Promise<void>) {
    setBusy(true); setError(""); setMessage("");
    try {await action();} catch (e) {setError(interfaceError(e,locale));} finally {setBusy(false);}
  }
  if (!account) return <AuthPanel configuration={configuration} onAccount={onAccount} />;
  return <section className="account-settings">
    <section className="form-section"><h2>{t("თქვენი ანგარიში", "Your account")}</h2>
      <div className="account-identity"><span className="avatar"><Icon name="user" /></span><div><strong>{account.email}</strong><p className="note">{t("შესული ხართ", "You are signed in")}</p></div></div>
      <div className="save-status"><Icon name={account.email_verified ? "check" : "info"} />{account.email_verified ? t("ელფოსტა დადასტურებულია", "Email verified") : t("ელფოსტა დასადასტურებელია", "Email not verified")}</div>
      {!account.email_verified && <><p>{t("ელფოსტით შესაბამისობების მისაღებად მისამართი ჯერ დაადასტურეთ.", "Verify your address before enabling email updates.")}</p><Button busy={busy} disabled={!configuration?.email.configured} onClick={() => void perform(async () => {
        await request("/api/me/verify-email", {method:"POST"}); setMessage(t("დადასტურების წერილი გასაგზავნად მომზადებულია. გაგზავნის შემდეგ შეამოწმეთ ელფოსტა.", "A verification email has been queued. Check your inbox after it is sent."));
      })}>{t("დადასტურების წერილის მოთხოვნა", "Request verification email")}</Button>{configuration && !configuration.email.configured && <p className="note">{t("ელფოსტის გაგზავნა ამჟამად მიუწვდომელია.", "Email delivery is currently unavailable.")}</p>}</>}
      {account.google_connected ? <p className="note">{t("Google ანგარიში დაკავშირებულია.", "Google account connected.")}</p> : configuration?.google_login && <a className="button-link button-secondary" href={apiUrl("/api/account/google/start")}>{t("Google ანგარიშის დაკავშირება", "Link Google account")}</a>}
      <p className="note">{t("Google შესვლა მხოლოდ ანგარიშს ადასტურებს. თქვენს Gmail წერილებს არ ვკითხულობთ.", "Google sign-in verifies your account. We do not read your Gmail messages.")}</p>
      <Button onClick={() => void perform(async () => {await request("/api/account/logout",{method:"POST"});onAccount(null);})} busy={busy}><Icon name="logout" />{t("ანგარიშიდან გასვლა", "Sign out")}</Button>
    </section>
    <section className="form-section"><h2>{t("წინა შეფასებებიდან გათვალისწინებული არჩევანი", "Preferences learned from feedback")}</h2><p>{t("თქვენს პირდაპირ არჩეულ პირობებს უპირატესობა აქვს. გამოტოვების მიზეზი მხოლოდ შესაბამის პირობას ცვლის.", "Your explicit preferences take priority. A skip reason affects only the relevant preference.")}</p>
      {account.inferred.length ? <ul className="fit-list">{account.inferred.map((item,index) => <li key={index}>{serviceText(item.value)} · {item.weight > 0 ? t("მეტი პრიორიტეტი", "Higher priority") : t("ნაკლები პრიორიტეტი", "Lower priority")}</li>)}</ul> : <p className="note">{t("შეფასებებიდან დამატებითი არჩევანი ჯერ არ არის.", "No additional preferences have been learned yet.")}</p>}
      <Button busy={busy} onClick={() => void perform(async () => {onAccount(await request<Account>("/api/me/reset-memory",{method:"POST"}));setMessage(t("დასკვნები განულებულია. პირდაპირ არჩეული პირობები შენარჩუნდა.", "Learned preferences reset. Your explicit preferences are unchanged."));})}>{t("შეფასებებიდან დასკვნების განულება", "Reset learned preferences")}</Button>
    </section>
    <section className="form-section danger-zone"><h2>{t("პროფილისა და მონაცემების მართვა", "Manage your profile & data")}</h2><p>{t("განულება პროფილის პირობებს ასუფთავებს. ანგარიშის წაშლა კი პირად მონაცემებს სამუდამოდ შლის.", "Reset clears your profile preferences. Account deletion permanently removes your personal account data.")}</p>
      <div className="actions"><Button onClick={() => {setConfirm("reset-profile");setConfirmation("");setError("");}}>{t("პროფილის განულება", "Reset profile")}</Button><Button variant="danger" onClick={() => {setConfirm("delete");setConfirmation("");setError("");}}>{t("ანგარიშის წაშლა", "Delete account")}</Button></div>
    </section>
    {error && !confirm && <Notice error>{error}</Notice>}{message && <Notice success>{message}</Notice>}
    <Modal open={!!confirm} title={confirm === "delete" ? t("ანგარიშის სამუდამოდ წაშლა", "Permanently delete account") : t("პროფილის განულება", "Reset profile")} onClose={() => {if (!busy) setConfirm(null);}}>
      <p>{confirm === "delete" ? t("წაიშლება ანგარიში, პროფილი, შენახულები, უკუკავშირი და შეტყობინებები. აღდგენა შეუძლებელია. ძველი დამოუკიდებელი ანონიმური კურსის ჩანაწერები ავტომატურად არ იშლება.", "Your account, profile, saved items, feedback and notifications will be deleted permanently. Independent anonymous course records are not automatically deleted.") : t("პირობები და დასკვნები განულდება. შენახული შესაძლებლობები დარჩება.", "Your preferences and learned signals will be reset. Saved opportunities will remain.")}</p>
      <Field label={t("დასადასტურებლად ჩაწერეთ ", "Type to confirm: ") + (confirm === "delete" ? "DELETE" : "RESET")}><input name="confirmation" value={confirmation} onChange={e => setConfirmation(e.target.value)} autoComplete="off" spellCheck={false} /></Field>
      {error && <Notice error>{error}</Notice>}
      <div className="actions"><Button variant="danger" busy={busy} disabled={confirmation !== (confirm === "delete" ? "DELETE" : "RESET")} onClick={() => void perform(async () => {
        if (confirm === "delete") {await request("/api/me/delete",{method:"POST",body:JSON.stringify({confirm:confirmation})});onAccount(null);}
        else onAccount(await request<Account>("/api/me/reset-profile",{method:"POST",body:JSON.stringify({confirm:confirmation})}));
        setConfirm(null);
      })}>{confirm === "delete" ? t("სამუდამოდ წაშლა", "Delete permanently") : t("პროფილის განულება", "Reset profile")}</Button><Button disabled={busy} onClick={() => setConfirm(null)}>{t("გაუქმება", "Cancel")}</Button></div>
    </Modal>
  </section>;
}
