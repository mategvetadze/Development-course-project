"use client";

import { FormEvent, useState } from "react";
import { apiUrl, request } from "@/lib/api";
import { Account, CATEGORY_LABELS, Category, NotificationPreferences, Preferences, ProductConfiguration, splitLabels, WORKPLACE_LABELS } from "@/lib/platform";
import { Button, Field, Modal, Notice } from "./ui";

export function AccountPanel({ account, configuration, onAccount }: {
  account: Account | null; configuration: ProductConfiguration | null; onAccount: (account: Account | null) => void;
}) {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [confirm, setConfirm] = useState<"delete" | "reset-profile" | null>(null);
  const [confirmation, setConfirmation] = useState("");

  async function perform(action: () => Promise<void>) {
    setBusy(true); setError(""); setMessage("");
    try { await action(); } catch (e) { setError(e instanceof Error ? e.message : "მოთხოვნა ვერ შესრულდა"); }
    finally { setBusy(false); }
  }
  async function authenticate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); const form = new FormData(event.currentTarget);
    await perform(async () => {
      const user = await request<Account>(`/api/account/${mode}`, {method: "POST", body: JSON.stringify({email: form.get("email"), password: form.get("password")})});
      onAccount(user);
    });
  }
  async function saveProfile(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!account) return;
    const form = new FormData(event.currentTarget);
    const value = (key: string) => String(form.get(key) || "");
    const cities = form.getAll("cities").map(String).concat(splitLabels(value("other_cities")));
    const preferences: Preferences = {
      study_field: value("study_field"), skills: splitLabels(value("skills")), experience_years: Number(value("experience_years")),
      student_status: value("student_status") as Preferences["student_status"], cities,
      workplaces: form.getAll("workplaces").map(String) as Preferences["workplaces"], schedule: value("schedule"),
      languages: splitLabels(value("languages")), salary_min_gel: value("salary_min_gel") === "" ? null : Number(value("salary_min_gel")),
      preferred_employers: splitLabels(value("preferred_employers")), categories: form.getAll("categories").map(String) as Category[],
      interests: splitLabels(value("interests")), hard_constraints: form.getAll("hard_constraints").map(String),
      exploration: form.has("exploration"), ai_personalization: form.has("ai_personalization"),
    };
    await perform(async () => {
      const user = await request<Account>("/api/me/preferences", {method: "POST", body: JSON.stringify({context_version: account.context_version, preferences})});
      onAccount(user); setMessage("პროფილი შენახულია. რეკომენდაციები განახლდება.");
    });
  }

  return <section className="stack">
    {error && <Notice error>{error}</Notice>}{message && <Notice>{message}</Notice>}
    {!account ? <div className="auth-panel card">
      <p className="eyebrow">თქვენი არჩევანი, ყველა მოწყობილობაზე</p>
      <h2>{mode === "login" ? "შედით ანგარიშში" : "შექმენით ანგარიში"}</h2>
      <p>შეინახეთ შესაძლებლობები და მიიღეთ თქვენზე მორგებული სია. ხუთ ბარათს ანგარიშის გარეშეც განიხილავთ.</p>
      <form onSubmit={authenticate} className="stack">
        <Field label="ელფოსტა"><input name="email" type="email" autoComplete="email" required maxLength={254} /></Field>
        <Field label="პაროლი" hint="მინიმუმ 10 სიმბოლო"><input name="password" type="password" autoComplete={mode === "login" ? "current-password" : "new-password"} minLength={10} maxLength={128} required /></Field>
        <Button type="submit" variant="primary" busy={busy}>{mode === "login" ? "შესვლა" : "ანგარიშის შექმნა"}</Button>
      </form>
      <div className="actions"><Button variant="ghost" onClick={() => { setMode(mode === "login" ? "register" : "login"); setError(""); }}>{mode === "login" ? "ახალი ანგარიში" : "უკვე მაქვს ანგარიში"}</Button></div>
      {configuration?.google_login ? <a className="inline-link" href={apiUrl("/api/account/google/start")}>Google-ით შესვლა</a> : <p className="note">Google-ით შესვლა ჯერ არ არის გამართული. ელფოსტითა და პაროლით შესვლა ხელმისაწვდომია.</p>}
      <p className="note">Google შესვლა მხოლოდ ანგარიშის ელფოსტას ადასტურებს. თქვენს Gmail წერილებს არ ვკითხულობთ.</p>
      <form className="stack section-seam" onSubmit={event => {
        event.preventDefault(); const form = new FormData(event.currentTarget);
        void perform(async () => { await request("/api/account/forgot-password", {method: "POST", body: JSON.stringify({email: form.get("recovery_email")})}); setMessage("თუ ანგარიში არსებობს, აღდგენის ბმული რიგშია. შეამოწმეთ ელფოსტა."); });
      }}><Field label="პაროლის აღდგენის ელფოსტა"><input type="email" name="recovery_email" required /></Field><Button type="submit" busy={busy}>აღდგენის ბმულის მოთხოვნა</Button></form>
    </div> : <>
      <div className="profile-summary"><h2>{account.onboarding_complete ? "თქვენი პროფილი" : "რით დავიწყოთ ძიება?"}</h2><p>პირობები შეგიძლიათ ნებისმიერ დროს შეცვალოთ. აუცილებელი პირობა გაფილტრავს აშკარა შეუსაბამობას; წყაროში უცნობი ფაქტი ცალკე გამოჩნდება.</p></div>
      <form key={account.context_version} onSubmit={saveProfile} className="stack">
        <div className="form-grid">
          <Field label="სასწავლო მიმართულება"><input name="study_field" maxLength={120} defaultValue={account.preferences.study_field} placeholder="მაგ. სამართალი, ბიზნესი, დიზაინი" /></Field>
          <Field label="უნარები" hint="გამოყავით მძიმით"><input name="skills" defaultValue={account.preferences.skills.join(", ")} /></Field>
          <Field label="გამოცდილება, წლები"><input type="number" name="experience_years" min={0} max={60} step={0.5} defaultValue={account.preferences.experience_years} /></Field>
          <Field label="სტატუსი"><select name="student_status" defaultValue={account.preferences.student_status}><option value="student">სტუდენტი</option><option value="graduate">კურსდამთავრებული</option><option value="other">სხვა</option></select></Field>
        </div>
        <fieldset><legend>სასურველი ქალაქები</legend><div className="actions">{["ქუთაისი", "თბილისი"].map(city => <label className="check-label" key={city}><input type="checkbox" name="cities" value={city} defaultChecked={account.preferences.cities.includes(city)} />{city}</label>)}</div>
          <Field label="სხვა ქალაქები" hint="გამოყავით მძიმით"><input name="other_cities" defaultValue={account.preferences.cities.filter(c => !["ქუთაისი", "თბილისი"].includes(c)).join(", ")} /></Field></fieldset>
        <fieldset><legend>სამუშაო ფორმატი</legend><div className="actions">{["remote", "hybrid", "onsite"].map(workplace => <label className="check-label" key={workplace}><input type="checkbox" name="workplaces" value={workplace} defaultChecked={account.preferences.workplaces.includes(workplace as Preferences["workplaces"][number])} />{WORKPLACE_LABELS[workplace]}</label>)}</div></fieldset>
        <div className="form-grid">
          <Field label="სასურველი განრიგი"><input name="schedule" maxLength={200} defaultValue={account.preferences.schedule} placeholder="მაგ. ნახევარი განაკვეთი" /></Field>
          <Field label="ენები" hint="გამოყავით მძიმით"><input name="languages" defaultValue={account.preferences.languages.join(", ")} /></Field>
          <Field label="მინიმალური ანაზღაურება, GEL" hint="ცარიელი ველი ნიშნავს, რომ მინიმუმი არ დაგიყენებიათ"><input type="number" min={0} max={1000000} name="salary_min_gel" defaultValue={account.preferences.salary_min_gel ?? ""} /></Field>
          <Field label="სასურველი დამსაქმებლები" hint="გამოყავით მძიმით"><input name="preferred_employers" defaultValue={account.preferences.preferred_employers.join(", ")} /></Field>
        </div>
        <fieldset><legend>რა გაინტერესებთ?</legend><div className="actions">{(Object.keys(CATEGORY_LABELS) as Category[]).map(category => <label key={category} className="check-label"><input type="checkbox" name="categories" value={category} defaultChecked={account.preferences.categories.includes(category)} />{CATEGORY_LABELS[category]}</label>)}</div><p className="note">აირჩიეთ მინიმუმ ერთი კატეგორია. კურსები და ჰაკათონები მხოლოდ თქვენი არჩევანით დაემატება.</p></fieldset>
        <Field label="კურსებისა და ჰაკათონების თემები" hint="მაგ. ფინანსები, დიზაინი, პროგრამირება. გამოყავით მძიმით"><input name="interests" defaultValue={account.preferences.interests.join(", ")} /></Field>
        <fieldset><legend>რომელი პირობებია აუცილებელი?</legend><div className="actions">{Object.entries({city: "ქალაქი", workplace: "ფორმატი", schedule: "განრიგი", experience: "გამოცდილება", salary: "ანაზღაურება", language: "ენა", student: "სტუდენტების დაშვება"}).map(([key, label]) => <label className="check-label" key={key}><input type="checkbox" name="hard_constraints" value={key} defaultChecked={account.preferences.hard_constraints.includes(key)} />{label}</label>)}</div></fieldset>
        <label className="check-label"><input type="checkbox" name="exploration" defaultChecked={account.preferences.exploration} />მაჩვენეთ ახალი მიმართულებებიც არჩეულ კატეგორიებში</label>
        <label className="check-label"><input type="checkbox" name="ai_personalization" defaultChecked={account.preferences.ai_personalization} />მსურს AI ახსნა. შესაბამისობისთვის საჭირო პროფილის მცირე ნაწილი და არჩევანის მოკლე კონტექსტი გაეგზავნება Google Gemini-ს. ელფოსტა არ იგზავნება. Free tier-ზე Google-მა ეს მონაცემები შეიძლება პროდუქტების გასაუმჯობესებლად გამოიყენოს.</label>
        <div className="actions"><Button type="submit" variant="primary" busy={busy}>პროფილის შენახვა</Button><Button onClick={() => {setConfirm("reset-profile"); setConfirmation("");}}>პროფილის განულება</Button></div>
      </form>
      <section className="section-seam"><h2>რას ითვალისწინებს თქვენი მეხსიერება</h2><p className="note">გამოტოვების მიზეზი მხოლოდ შესაბამის პირობას ცვლის. განრიგის გამო გამოტოვება ორგანიზაციის უარყოფას არ ნიშნავს. პირდაპირ არჩეულ პირობებს უპირატესობა აქვს.</p>
        {account.inferred.length ? <ul className="fit-list">{account.inferred.map((item, index) => <li key={`${item.event_id}:${index}`}>{item.value} · {item.weight > 0 ? "დადებითი სიგნალი" : "ნაკლები პრიორიტეტი"}</li>)}</ul> : <p>დასკვნები ჯერ არ შეგვინახავს.</p>}
        <Button busy={busy} onClick={() => void perform(async () => { onAccount(await request<Account>("/api/me/reset-memory", {method: "POST"})); setMessage("მეხსიერება განულებულია. პირდაპირ არჩეული პირობები შენარჩუნდა."); })}>დასკვნების განულება</Button>
      </section>
      <NotificationSettings account={account} configuration={configuration} onAccount={onAccount} />
      <section className="card section-seam"><h2>ანგარიში</h2><p>{account.email} · {account.email_verified ? "დადასტურებული ელფოსტა" : "ელფოსტა დასადასტურებელია"}</p>
        {!account.email_verified && <Button busy={busy} onClick={() => void perform(async () => {await request("/api/me/verify-email", {method: "POST"}); setMessage("დადასტურების წერილი რიგშია. გაგზავნას ფონური მუშაკი შეასრულებს.");})}>ელფოსტის დადასტურება</Button>}
        {configuration?.google_login && !account.google_connected && <a className="inline-link" href={apiUrl("/api/account/google/start")}>Google ანგარიშის დაკავშირება</a>}
        <div className="actions"><Button busy={busy} onClick={() => void perform(async () => {await request("/api/account/logout", {method: "POST"}); onAccount(null);})}>ანგარიშიდან გასვლა</Button><Button variant="danger" onClick={() => {setConfirm("delete"); setConfirmation("");}}>ანგარიშის წაშლა</Button></div>
      </section>
    </>}
    <Modal open={!!confirm} title={confirm === "delete" ? "ანგარიშის სამუდამოდ წაშლა" : "პროფილის განულება"} onClose={() => setConfirm(null)}>
      <p>{confirm === "delete" ? "წაიშლება ანგარიში, პროფილი, შენახულები, უკუკავშირი და შეტყობინებები. აღდგენა შეუძლებელია. დამოუკიდებელი ანონიმური კურსის ჩანაწერები ავტომატურად არ გადაერქმევა." : "სასურველი პირობები და დასკვნები განულდება. შენახული შესაძლებლობები დარჩება."}</p>
      <Field label={`დასადასტურებლად ჩაწერეთ ${confirm === "delete" ? "DELETE" : "RESET"}`}><input value={confirmation} onChange={event => setConfirmation(event.target.value)} autoComplete="off" /></Field>
      <div className="actions"><Button variant="danger" disabled={confirmation !== (confirm === "delete" ? "DELETE" : "RESET")} busy={busy} onClick={() => void perform(async () => {
        if (confirm === "delete") { await request("/api/me/delete", {method: "POST", body: JSON.stringify({confirm: confirmation})}); onAccount(null); }
        else onAccount(await request<Account>("/api/me/reset-profile", {method: "POST", body: JSON.stringify({confirm: confirmation})}));
        setConfirm(null);
      })}>{confirm === "delete" ? "ანგარიშის სამუდამოდ წაშლა" : "პროფილის განულება"}</Button><Button onClick={() => setConfirm(null)}>გაუქმება</Button></div>
    </Modal>
  </section>;
}

function NotificationSettings({account, configuration, onAccount}: {account: Account; configuration: ProductConfiguration | null; onAccount: (account: Account) => void}) {
  const [busy, setBusy] = useState(false), [message, setMessage] = useState(""), [error, setError] = useState("");
  const prefs = account.notification_preferences;
  return <section className="section-seam"><h2>შეტყობინებების არჩევანი</h2><p>Gmail მისამართზე წერილის მიღებას Gmail-ის წაკითხვის ნებართვა არ სჭირდება.</p>
    {!configuration?.email.configured && <Notice>ელფოსტის გამგზავნი ჯერ მიუწვდომელია. ანგარიშის შიდა შეტყობინებები ხელმისაწვდომია.</Notice>}
    <form className="stack" onSubmit={async event => {
      event.preventDefault(); const form = new FormData(event.currentTarget); setBusy(true);setError("");setMessage("");
      const body: NotificationPreferences = {inbox: form.has("inbox"), email: form.has("email"), paused: form.has("paused"), cadence: String(form.get("cadence")) as NotificationPreferences["cadence"], quiet_start: Number(form.get("quiet_start")), quiet_end: Number(form.get("quiet_end")), threshold: Number(form.get("threshold")), max_per_day: Number(form.get("max_per_day"))};
      try { await request("/api/me/notifications/preferences", {method: "POST", body: JSON.stringify(body)}); onAccount({...account, notification_preferences: body});setMessage("შეტყობინებების არჩევანი შენახულია."); }
      catch (e) {setError(e instanceof Error ? e.message : "შენახვა ვერ მოხერხდა");} finally {setBusy(false);}
    }}>
      <label className="check-label"><input name="inbox" type="checkbox" defaultChecked={prefs.inbox} />შიდა შეტყობინებები</label>
      <label className="check-label"><input name="email" type="checkbox" defaultChecked={prefs.email} disabled={!account.email_verified} />ვეთანხმები შესაბამისი შესაძლებლობების ელფოსტით მიღებას{!account.email_verified && " (ჯერ დაადასტურეთ ელფოსტა)"}</label>
      <div className="form-grid"><Field label="სიხშირე"><select name="cadence" defaultValue={prefs.cadence}><option value="instant">აღმოჩენის შემდეგ, შემოწმების ციკლში</option><option value="daily">დღეში ერთი კრებული</option><option value="digest">კვირის კრებული, ორშაბათს</option></select></Field>
        <Field label="დღეში მაქსიმუმ შესაძლებლობები"><input name="max_per_day" type="number" min={1} max={10} defaultValue={prefs.max_per_day} /></Field>
        <Field label="სიმშვიდის საათები, დასაწყისი (თბილისი)"><input name="quiet_start" type="number" min={0} max={23} defaultValue={prefs.quiet_start} /></Field>
        <Field label="სიმშვიდის საათები, დასასრული (თბილისი)"><input name="quiet_end" type="number" min={0} max={23} defaultValue={prefs.quiet_end} /></Field>
        <Field label="შესაბამისობის მინიმალური ქულა, 0–100"><input name="threshold" type="number" min={0} max={100} defaultValue={prefs.threshold} /></Field></div>
      <label className="check-label"><input name="paused" type="checkbox" defaultChecked={prefs.paused} />ყველა ახალი შეტყობინების დროებით შეჩერება</label>
      <Button type="submit" variant="primary" busy={busy}>შეტყობინებების არჩევანის შენახვა</Button>
      {error && <Notice error>{error}</Notice>}{message && <Notice>{message}</Notice>}
    </form>
  </section>;
}
