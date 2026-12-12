"use client";

import { FormEvent, useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { request } from "@/lib/api";
import { CardSet } from "@/lib/cards";
import { Account, CATEGORY_LABELS, Category, Feed, formatDate, InboxItem, OpportunityItem, ProductConfiguration, WORKPLACE_LABELS } from "@/lib/platform";
import { AccountPanel } from "./AccountPanel";
import { StudentCardSet } from "./StudentCardSet";
import { Button, Empty, Field, Icon, Modal, Notice } from "./ui";

type View = "feed" | "cards" | "saved" | "notifications" | "settings" | "history";
const NAV: {id: View; label: string; icon: "feed" | "cards" | "save" | "bell" | "settings"}[] = [
  {id: "feed", label: "რეკომენდაციები", icon: "feed"}, {id: "cards", label: "კვირის ხუთი ბარათი", icon: "cards"},
  {id: "saved", label: "შენახული", icon: "save"}, {id: "notifications", label: "შეტყობინებები", icon: "bell"},
  {id: "settings", label: "პროფილი და პარამეტრები", icon: "settings"},
];

export function StudentWorkspace({cardSet, cardError, source, initialView}: {cardSet: CardSet | null; cardError: string | null; source: string; initialView: View}) {
  const [view, setView] = useState<View>(initialView);
  const [account, setAccount] = useState<Account | null>(null), [configuration, setConfiguration] = useState<ProductConfiguration | null>(null);
  const [checkingAccount, setCheckingAccount] = useState(true), [feed, setFeed] = useState<Feed | null>(null);
  const [loading, setLoading] = useState(false), [error, setError] = useState(""), [message, setMessage] = useState("");
  const [category, setCategory] = useState<Category | "">(""), [group, setGroup] = useState("employment");
  const [search, setSearch] = useState(""), [city, setCity] = useState(""), [workplace, setWorkplace] = useState("");
  const [sort, setSort] = useState("recommended"), [explore, setExplore] = useState(false), [revision, setRevision] = useState(0);
  const [selected, setSelected] = useState<OpportunityItem | null>(null), [dismiss, setDismiss] = useState<OpportunityItem | null>(null);
  const [pending, setPending] = useState<string | null>(null), [inbox, setInbox] = useState<InboxItem[]>([]), [inboxMore, setInboxMore] = useState(false), [inboxPage, setInboxPage] = useState(1);
  const generation = useRef(0), inFlight = useRef(false), events = useRef<Record<string, string>>({});
  const detailTrigger = useRef<HTMLElement | null>(null);
  const [challenge, setChallenge] = useState<{action: string; token: string} | null>(null), [newPassword, setNewPassword] = useState("");

  useEffect(() => {
    let active = true;
    void request<Account>("/api/me").then(user => {if (active) setAccount(user);}).catch(() => {}).finally(() => {if (active) setCheckingAccount(false);});
    void request<ProductConfiguration>("/api/account/configuration").then(value => {if (active) setConfiguration(value);}).catch(() => {});
    const query = new URLSearchParams(window.location.search);
    if (query.get("token") && ["verify_email", "reset_password"].includes(query.get("action") || "")) {
      setChallenge({action: query.get("action")!, token: query.get("token")!});
      window.history.replaceState(null, "", window.location.pathname);
    }
    return () => {active = false;};
  }, []);

  function navigate(next: View) {
    setView(next); setError(""); setMessage("");
    const query = new URLSearchParams(window.location.search); query.set("view", next);
    window.history.replaceState(null, "", `${window.location.pathname}?${query}`);
  }
  function updateAccount(user: Account | null) {setAccount(user); setRevision(v => v + 1);}

  const loadFeed = useCallback(async (page = 1) => {
    const current = ++generation.current;
    setLoading(true); setError("");
    const query = new URLSearchParams({page: String(page), q: search, sort, explore: String(explore)});
    if (category) query.set("category", category);
    if (view === "feed") query.set("group", group);
    if (city) query.set("city", city);
    if (workplace) query.set("workplace", workplace);
    if (view === "saved") query.set("saved", "true");
    if (view === "history") query.set("history", "true");
    try {
      const data = await request<Feed>(`/api/opportunities?${query}`);
      if (current === generation.current) setFeed(previous => page > 1 && previous ? {...data, items: [...previous.items, ...data.items.filter(item => !previous.items.some(old => old.id === item.id))]} : data);
    } catch (e) {if (current === generation.current) setError(e instanceof Error ? e.message : "სია ვერ ჩაიტვირთა");}
    finally {if (current === generation.current) setLoading(false);}
  }, [category, city, explore, group, search, sort, view, workplace]);
  const invalidateFeed = useCallback(() => {generation.current++;}, []);

  useEffect(() => {
    if (checkingAccount || !["feed", "saved", "history"].includes(view) || ((view === "saved" || view === "history") && !account)) return;
    void loadFeed();
    return invalidateFeed;
  }, [view, account, checkingAccount, invalidateFeed, loadFeed, revision]);

  const loadInbox = useCallback(async (page = 1) => {
    setLoading(true); setError("");
    try {const data = await request<{items: InboxItem[]; has_more: boolean}>(`/api/me/notifications?page=${page}`); setInbox(old => page === 1 ? data.items : [...old, ...data.items]); setInboxMore(data.has_more);setInboxPage(page);}
    catch (e) {setError(e instanceof Error ? e.message : "შეტყობინებები ვერ ჩაიტვირთა");} finally {setLoading(false);}
  }, []);
  useEffect(() => {if (view === "notifications" && account) void loadInbox();}, [view, account, loadInbox]);

  async function feedback(item: OpportunityItem, action: string, reason?: string) {
    if (!account) {setSelected(null);setDismiss(null);navigate("settings");setMessage("შესანახად და შეფასებისთვის შედით ანგარიშში.");return;}
    if (inFlight.current) return;
    inFlight.current = true; setPending(item.id);setError("");
    const key = `${item.id}:${action}:${reason || ""}`;
    const eventId = events.current[key] ||= crypto.randomUUID();
    try {
      await request(`/api/opportunities/${item.id}/feedback`, {method: "POST", body: JSON.stringify({event_id: eventId, action, reason: reason || null})});
      delete events.current[key];
      const state = {...item.state, ...(action === "save" || action === "unsave" ? {saved: action === "save"} : {}), ...(action === "dismiss" || action === "restore" ? {dismissed: action === "dismiss"} : {}), ...(action === "open_original" ? {opened_at: new Date().toISOString()} : {})};
      setSelected(old => old?.id === item.id ? {...old, state} : old);
      setFeed(old => old ? {...old, items: old.items.map(row => row.id === item.id ? {...row, state} : row).filter(row => action !== "dismiss" || view === "history" || row.id !== item.id)} : old);
      setDismiss(null);setMessage(action === "save" ? "შენახულია" : action === "unsave" ? "ამოღებულია შენახულებიდან" : action === "open_original" ? "ორიგინალი გაიხსნა. განაცხადის გაგზავნა წყაროზე სრულდება." : "შეფასება შენახულია. შემდეგი სია მას გაითვალისწინებს.");
    } catch (e) {setError(e instanceof Error ? e.message : "მოქმედება ვერ შეინახა");}
    finally {inFlight.current = false;setPending(null);}
  }
  async function openDetail(item: OpportunityItem) {
    detailTrigger.current = document.activeElement as HTMLElement | null;
    setError("");setPending(item.id);
    try {setSelected(await request<OpportunityItem>(`/api/opportunities/${item.id}`));}
    catch (e) {setError(e instanceof Error ? e.message : "დეტალები მიუწვდომელია");} finally {setPending(null);}
  }
  function openOriginal(item: OpportunityItem) {
    window.open(item.url, "_blank", "noopener,noreferrer");
    if (account) void feedback(item, "open_original");
  }
  const privateView = ["saved", "notifications", "settings", "history"].includes(view);
  const showAccount = view === "settings" || (privateView && !account && !checkingAccount);
  const categories: Category[] = group === "employment" ? ["job", "internship"] : ["course", "hackathon"];

  return <>
    <header className="topbar"><Link className="brand" href="/"><span className="brand-mark"><Icon name="cards" /></span>CareerCards</Link><Button variant="ghost" onClick={() => navigate("settings")}>{account ? "ჩემი პროფილი" : "შესვლა"}</Button></header>
    <main id="content"><div className="workspace">
      <nav className="side-nav" aria-label="მთავარი ნავიგაცია">{NAV.map(item => <Button key={item.id} onClick={() => navigate(item.id)} aria-current={view === item.id ? "page" : undefined}><Icon name={item.icon} />{item.label}</Button>)}<Button onClick={() => navigate("history")} aria-current={view === "history" ? "page" : undefined}>არჩევანის ისტორია</Button></nav>
      <div className="workspace-body">
        <div className="page-header"><div><p className="eyebrow">კარიერის შემდეგი ნაბიჯი</p><h1>{view === "feed" ? "შესაძლებლობები თქვენთვის" : view === "cards" ? "ხუთი ბარათი. ხუთი გადაწყვეტილება." : view === "saved" ? "რაც მოგვიანებით გჭირდებათ" : view === "notifications" ? "თქვენი შეტყობინებები" : view === "history" ? "თქვენი არჩევანის ისტორია" : "თქვენი არჩევანის სივრცე"}</h1></div></div>
        {error && <Notice error>{error} <Button small onClick={() => {if (view === "notifications") void loadInbox();else void loadFeed();}}>ხელახლა ცდა</Button></Notice>}
        {message && <Notice>{message}</Notice>}
        {checkingAccount && privateView ? <Notice>ანგარიშის შემოწმება…</Notice> : showAccount ? <AccountPanel account={account} configuration={configuration} onAccount={updateAccount} /> : view === "cards" ? <>
          <p>ამ კვირის ხუთი სამსახური ან სტაჟირება. გახსენით ორიგინალი ან გამოტოვეთ მიზეზით. არჩევანი სერვერზე ინახება; ორიგინალის გახსნა განაცხადის გაგზავნას არ ნიშნავს.</p>
          <p className="note">ანონიმური გადაწყვეტილებები და დასრულების დრო ინახება. PostHog-ში მხოლოდ განსაზღვრული მოქმედებები იგზავნება. <Link href="/privacy">კონფიდენციალურობა</Link></p>
          {cardError ? <Notice error>{cardError}</Notice> : cardSet ? <StudentCardSet set={cardSet} source={source} /> : <Empty title="ამ კვირის ხუთეული ჯერ არ გამოქვეყნებულა"><p>მანამდე შეგიძლიათ რეკომენდაციების სია დაათვალიეროთ.</p><Button onClick={() => navigate("feed")}>შესაძლებლობების ნახვა</Button></Empty>}
        </> : view === "notifications" ? <section className="stack" aria-busy={loading}>
          <p>ახალი, მოქმედი შესაბამისობები. წერილის „მიღებული“ სტატუსი გამგზავნი სერვერის მიღებას აღნიშნავს.</p>
          {loading && <Notice>შეტყობინებები იტვირთება…</Notice>}
          {!loading && !inbox.length && <Empty title="ახალი შეტყობინება ჯერ არ არის"><p>მაღალი შესაბამისობის ახალი ჩანაწერი აქ გამოჩნდება. სიხშირე და მინიმალური ქულა პარამეტრებიდან შეცვალეთ.</p><Button onClick={() => navigate("settings")}>შეტყობინებების არჩევანი</Button></Empty>}
          {inbox.map(item => <article className="inbox-row" data-unread={!item.read_at} key={item.id}><p className="note">{formatDate(item.created_at)} · {item.read_at ? "წაკითხულია" : "ახალია"}</p><h2>{item.title}</h2><p>{item.body}</p><p className="note">{item.opportunity_status === "expired" ? "ვადა დასრულებულია" : "წყაროზე გადაამოწმეთ მიმდინარე პირობები"}{item.email_status && ` · ელფოსტა: ${item.email_status === "accepted" ? "გამგზავნმა მიიღო" : item.email_status === "uncertain" ? "მიღება დაუდასტურებელია" : "რიგშია ან შეჩერებულია"}`}</p><Button onClick={async () => {detailTrigger.current = document.activeElement as HTMLElement | null;try {await request(`/api/me/notifications/${item.id}/read`, {method: "POST"});setInbox(old => old.map(n => n.id === item.id ? {...n, read_at: new Date().toISOString()} : n));setSelected(await request<OpportunityItem>(`/api/opportunities/${item.opportunity_id}`));} catch (e) {setError(e instanceof Error ? e.message : "ვერ გაიხსნა");}}}>შესაძლებლობის ნახვა</Button></article>)}
          {inboxMore && <Button busy={loading} onClick={() => void loadInbox(inboxPage + 1)}>მეტის ჩატვირთვა</Button>}
        </section> : <>
          {!account && <div className="profile-summary"><h2>იპოვეთ ის, რაც თქვენს გეგმებს ერგება</h2><p>დაიწყეთ საჯარო სიით. პროფილის დამატებით ქალაქს, განრიგსა და ინტერესებს გავითვალისწინებთ.</p><Button onClick={() => navigate("settings")}>ჩემი პირობების დამატება</Button></div>}
          {account && !account.onboarding_complete && <Notice>თქვენი რეკომენდაციების მოსამზადებლად შეავსეთ მოკლე პროფილი. <Button small onClick={() => navigate("settings")}>პროფილის შევსება</Button></Notice>}
          {view === "feed" && <><div className="category-tabs" aria-label="შესაძლებლობის ჯგუფი"><Button aria-pressed={group === "employment"} onClick={() => {setGroup("employment");setCategory("");}}>სამსახური და სტაჟირება</Button><Button aria-pressed={group === "learning"} onClick={() => {setGroup("learning");setCategory("");}}>კურსი და ჰაკათონი</Button></div><div className="category-tabs" aria-label="კატეგორია"><Button aria-pressed={!category} onClick={() => setCategory("")}>ორივე</Button>{categories.map(value => <Button key={value} aria-pressed={category === value} onClick={() => setCategory(value)}>{CATEGORY_LABELS[value]}</Button>)}</div></>}
          <form className="filter-grid" role="search" onSubmit={(event: FormEvent<HTMLFormElement>) => {event.preventDefault(); const data = new FormData(event.currentTarget);setSearch(String(data.get("search") || ""));setRevision(v => v + 1);}}>
            <Field label="მოძებნეთ პოზიცია ან ორგანიზაცია"><input name="search" type="search" maxLength={120} defaultValue={search} /></Field>
            <Field label="ქალაქი"><select value={city} onChange={event => setCity(event.target.value)}><option value="">ყველა ქალაქი</option><option>ქუთაისი</option><option>თბილისი</option><option>ბათუმი</option></select></Field>
            <Field label="ფორმატი"><select value={workplace} onChange={event => setWorkplace(event.target.value)}><option value="">ყველა ფორმატი</option>{["remote", "hybrid", "onsite"].map(value => <option value={value} key={value}>{WORKPLACE_LABELS[value]}</option>)}</select></Field>
            <Button type="submit"><Icon name="search" />ძებნა</Button>
            <Field label="დალაგება"><select value={sort} onChange={event => setSort(event.target.value)}><option value="recommended">შესაბამისობით</option><option value="newest">ახლად დამატებული</option><option value="deadline">უახლოესი ვადა</option></select></Field>
            <label className="check-label"><input type="checkbox" checked={explore} onChange={event => setExplore(event.target.checked)} />ახალი მიმართულებების აღმოჩენა</label>
          </form>
          {feed?.partial_sources && <Notice>ზოგი წყაროს განახლება დაგვიანებულია. უკვე შეგროვებული შესაძლებლობები ხელმისაწვდომია; პირობები ორიგინალზე გადაამოწმეთ.</Notice>}
          {feed?.ai_deferred_until && <Notice>AI ახსნა დროებით შეჩერებულია ლიმიტის გამო. არსებული მონაცემები და პროფილის პირობებით დალაგება მუშაობს.</Notice>}
          <p className="note">{feed?.last_checked_at ? `ბოლო წარმატებული შემოწმება: ${formatDate(feed.last_checked_at)}` : "პირველი წარმატებული შემოწმება ჯერ არ დასრულებულა"}{feed && ` · ნაპოვნია ${feed.total}`}</p>
          <section aria-busy={loading} aria-label="შესაძლებლობების სია">
            {loading && <Notice>შესაძლებლობები იტვირთება…</Notice>}
            {!loading && feed && !feed.items.length && <Empty title={view === "saved" ? "ჯერ არაფერი შეგინახავთ" : view === "history" ? "ჯერ არჩევანი არ დაგიფიქსირებიათ" : "ამ პირობებით ახალი შესაძლებლობა არ ჩანს"}><p>{view === "saved" ? "თქვენთვის საინტერესო ჩანაწერზე „შენახვას“ დააჭირეთ." : "შეცვალეთ ქალაქი ან კატეგორია, სცადეთ სხვა საძიებო სიტყვა ან დააბრუნეთ უფრო ფართო პირობები."}</p><Button onClick={() => {setCity("");setWorkplace("");setCategory("");setSearch("");setExplore(true);setRevision(v => v + 1);}}>პირობების გაფართოება</Button></Empty>}
            <div className="opportunity-grid">{feed?.items.map(item => <OpportunityCard item={item} key={item.id} pending={pending === item.id} onDetail={() => void openDetail(item)} onSave={() => void feedback(item, item.state.saved ? "unsave" : "save")} onDismiss={() => setDismiss(item)} />)}</div>
            {feed?.has_more && <div className="actions"><Button busy={loading} onClick={() => void loadFeed(feed.page + 1)}>მეტის ჩატვირთვა</Button></div>}
            {feed?.candidate_pool_limited && <p className="note">სია შეზღუდულია ბოლო 2,000 ჩანაწერით. ძიებით ან ფილტრებით დააზუსტეთ შედეგები.</p>}
          </section>
        </>}
        <p className="privacy-line">CareerCards სტუდენტური პროექტია. პროფილი და შენახულები თქვენს ანგარიშს ეკუთვნის. AI გამოიყენება მითითებული პირობებით; ხუთბარათიანი ანონიმური მეტრიკა ცალკე ითვლება. <Link href="/privacy">მონაცემები და კონფიდენციალურობა</Link> · <Link href="/admin">კურატორის სივრცე</Link></p>
      </div>
    </div></main>
    <Modal open={!!selected} title={selected?.data.title || "შესაძლებლობა"} returnFocusRef={detailTrigger} onClose={() => setSelected(null)}>{selected && <>
      {error && <Notice error>{error}</Notice>}{message && <Notice>{message}</Notice>}
      <p>{selected.data.organization || "ორგანიზაცია უცნობია"} · {CATEGORY_LABELS[selected.data.category]}</p>
      {selected.status === "expired" && <Notice>ამ შესაძლებლობის ვადა დასრულებულია.</Notice>}
      <OpportunityFacts item={selected} expanded />
      <h3>რატომ გამოჩნდა თქვენს სიაში</h3><ul className="fit-list">{selected.match.reasons.length ? selected.match.reasons.map(reason => <li key={reason}>{reason}</li>) : <li>მეტი შესაბამისობისთვის დააზუსტეთ პროფილი.</li>}{selected.match.caveats.map(reason => <li key={reason}>{reason}</li>)}</ul>
      <details><summary>შესაბამისობის ქულის შემადგენლობა</summary><ul className="fit-list">{Object.entries(selected.match.components).map(([key, value]) => <li key={key}>{({base:"საწყისი ქულა",field:"მიმართულება",city:"ქალაქი",workplace:"ფორმატი",schedule:"განრიგი",experience:"გამოცდილება",salary:"ანაზღაურება",language:"ენა",employer:"ორგანიზაცია",skills:"უნარები",interests:"ინტერესები",feedback:"უკუკავშირი"} as Record<string,string>)[key] || key}: {value}</li>)}</ul></details>
      <h3>წყაროს აღწერა</h3><p className="detail-text">{selected.data.description || "აღწერა წყაროში დაზუსტებული არ არის."}</p>
      <p className="note">პირველად ნანახია: {formatDate(selected.first_seen_at)} · ბოლო შემოწმება: {formatDate(selected.last_seen_at)}</p>
      <ul className="fit-list">{selected.sources.map(s => <li key={s.source_id}><a href={s.url} target="_blank" rel="noopener noreferrer">{s.name}</a> · {formatDate(s.last_seen_at)}</li>)}</ul>
      <div className="actions"><Button variant="primary" busy={pending === selected.id} onClick={() => openOriginal(selected)} disabled={selected.status === "expired"}>{selected.data.category === "course" || selected.data.category === "hackathon" ? "რეგისტრაციის წყაროს გახსნა" : "განაცხადის წყაროს გახსნა"}<Icon name="arrow" /></Button><Button onClick={() => void feedback(selected, selected.state.saved ? "unsave" : "save")} busy={pending === selected.id}>{selected.state.saved ? "შენახულიდან ამოღება" : "შენახვა"}</Button></div>
      <p className="note">ორიგინალის გახსნა განაცხადის ან რეგისტრაციის დასრულებას არ ნიშნავს.</p><div className="actions"><Button small onClick={() => void feedback(selected, "helpful")} busy={pending === selected.id}>შესაბამისი იყო</Button><Button small onClick={() => setDismiss(selected)} busy={pending === selected.id}>არ შემეფერება</Button>{selected.state.dismissed && <Button small onClick={() => void feedback(selected, "restore")}>სიაში დაბრუნება</Button>}</div>
    </>}</Modal>
    <Modal open={!!dismiss} title="რატომ არ შეგეფერებათ?" onClose={() => setDismiss(null)}>{error && <Notice error>{error}</Notice>}<p>მიზეზი შემდეგი რეკომენდაციების გაუმჯობესებაში დაგვეხმარება.</p><div className="stack">{Object.entries({not_my_field:"სხვა მიმართულება მაინტერესებს",not_eligible:"მოთხოვნებს ვერ ვაკმაყოფილებ",hours:"განრიგი არ მერგება",pay:"ანაზღაურება არ მერგება",not_interested:"არ მაინტერესებს",other:"სხვა მიზეზი"}).map(([reason,label]) => <Button key={reason} busy={pending === dismiss?.id} onClick={() => {if (dismiss) void feedback(dismiss, "dismiss", reason);}}>{label}</Button>)}</div></Modal>
    <Modal open={!!challenge} title={challenge?.action === "reset_password" ? "ახალი პაროლი" : "ელფოსტის დადასტურება"} onClose={() => setChallenge(null)}><form className="stack" onSubmit={async event => {
      event.preventDefault();if (!challenge) return;setLoading(true);setError("");
      try {await request(`/api/account/${challenge.action === "reset_password" ? "reset-password" : "verify-email"}`, {method:"POST",body:JSON.stringify({token:challenge.token,...(challenge.action === "reset_password" ? {password:newPassword} : {})})});setChallenge(null);navigate("settings");setMessage("მოქმედება წარმატებით დასრულდა. შეგიძლიათ ანგარიშში შესვლა.");} catch(e){setError(e instanceof Error?e.message:"მოქმედება ვერ შესრულდა");}finally{setLoading(false);}
    }}>{challenge?.action === "reset_password" && <Field label="ახალი პაროლი, მინიმუმ 10 სიმბოლო"><input type="password" minLength={10} maxLength={128} autoComplete="new-password" required value={newPassword} onChange={event=>setNewPassword(event.target.value)} /></Field>}<Button type="submit" variant="primary" busy={loading}>{challenge?.action === "reset_password" ? "პაროლის შეცვლა" : "ელფოსტის დადასტურება"}</Button>{error && <Notice error>{error}</Notice>}</form></Modal>
  </>;
}

function OpportunityCard({item, pending, onDetail, onSave, onDismiss}: {item: OpportunityItem; pending: boolean; onDetail: () => void; onSave: () => void; onDismiss: () => void}) {
  return <article className="card"><div className="card-top"><span className="badge">{CATEGORY_LABELS[item.data.category]}</span>{item.state.saved && <span className="badge badge-selected"><Icon name="check" />შენახულია</span>}</div>
    <h2><button className="opportunity-title" onClick={onDetail}>{item.data.title}</button></h2><p className="note">{item.data.organization || "ორგანიზაცია უცნობია"} · {item.data.city || "ქალაქი უცნობია"}</p>
    <OpportunityFacts item={item} />
    {item.match.reasons[0] && <p className="note">{item.match.reasons[0]}</p>}
    {item.data.student_eligibility === "unknown" && <p className="note">სტუდენტის დასაშვებობა დაუზუსტებელია</p>}
    <div className="opportunity-footer"><Button small onClick={onDetail} busy={pending}>დეტალები</Button><div className="actions"><Button small onClick={onSave} busy={pending} aria-pressed={item.state.saved}><Icon name="save" />{item.state.saved ? "ამოღება" : "შენახვა"}</Button><Button small variant="ghost" onClick={onDismiss} disabled={pending}>გამოტოვება</Button></div></div>
  </article>;
}

function OpportunityFacts({item, expanded = false}: {item: OpportunityItem; expanded?: boolean}) {
  const d = item.data, learning = d.category === "course" || d.category === "hackathon";
  const facts = [
    [learning ? d.category === "hackathon" ? "პრიზი" : "საფასური" : "ანაზღაურება", d.category === "hackathon" ? d.prize : d.category === "course" ? d.is_free === true ? "უფასოა" : d.fee : d.salary],
    ["ბოლო ვადა", d.deadline ? formatDate(d.deadline) : d.deadline_raw ? `${d.deadline_raw} (არასრული თარიღი)` : "უცნობია"],
    ["ფორმატი", WORKPLACE_LABELS[d.workplace]], ["განრიგი", d.schedule],
    ...(expanded ? [["მიმართულება", d.field], ["სტუდენტები", d.student_eligibility === "eligible" ? "დაშვებულია წყაროს მიხედვით" : d.student_eligibility === "ineligible" ? "წყაროს მოთხოვნას არ შეესაბამება" : "უცნობია"], ["გამოცდილება", d.experience], ["გამოქვეყნდა", formatDate(d.published_date)], ["ენები", d.languages.join(", ")], ["დასაშვებობის პირობა", d.eligibility_text], ...(learning ? [["თემა", d.topic], ["წინაპირობა", d.prerequisites], ["დაწყება", formatDate(d.start_date)]] : [])] : []),
  ];
  return <dl className="meta">{facts.map(([label,value]) => <div key={label}><dt>{label}</dt><dd>{value || "წყაროში არ არის მითითებული"}</dd></div>)}</dl>;
}
