"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { APIError, request } from "@/lib/api";
import { CardSet } from "@/lib/cards";
import { LanguageSwitch, useLocale } from "@/lib/locale";
import { Account, ProductConfiguration } from "@/lib/platform";
import { interfaceError, Locale } from "@/lib/translations";
import { AccountPanel } from "./AccountPanel";
import { AuthPanel } from "./AuthPanel";
import { NotificationInbox } from "./NotificationInbox";
import { NotificationSettings } from "./NotificationSettings";
import { ProfileForm } from "./ProfileForm";
import { SearchWorkspace } from "./SearchWorkspace";
import { StudentCardSet } from "./StudentCardSet";
import { Button, Empty, Field, Icon, Modal, Notice } from "./ui";

type View = "feed" | "cards" | "saved" | "notifications" | "profile" | "account" | "history";
const privateViews: View[] = ["saved","history","profile","account","notifications"];
function parseView(value: string | null): View {
  return value === "settings" ? "profile" : ["cards","saved","notifications","profile","account","history"].includes(value || "") ? value as View : "feed";
}
export function StudentWorkspace({cardSet,cardError,source,initialView}: {
  cardSet: CardSet | null; cardError: string | null; source: string; initialView: View | "settings";
}) {
  const {locale,t,serviceText}=useLocale();
  const [view,setView]=useState<View>(parseView(initialView));
  const [account,setAccount]=useState<Account|null>(null),[configuration,setConfiguration]=useState<ProductConfiguration|null>(null);
  const [checking,setChecking]=useState(true),[accountError,setAccountError]=useState<unknown>(null),[error,setError]=useState<unknown>(null);
  const [busy,setBusy]=useState(false),[leaveTo,setLeaveTo]=useState<View|"logout"|null>(null);
  const [challenge,setChallenge]=useState<{action:string;token:string}|null>(null),[password,setPassword]=useState("");
  const dirty=useRef(false);
  const heading=useRef<HTMLHeadingElement|null>(null),previousView=useRef(view);
  useEffect(()=>{
    if(previousView.current!==view){heading.current?.focus();previousView.current=view;}
  },[view]);
  const onDirtyChange=useCallback((value:boolean)=>{dirty.current=value;},[]);
  const checkAccount=useCallback(async()=>{
    setChecking(true);setAccountError(null);
    try{setAccount(await request<Account>("/api/me"));}
    catch(e){if(e instanceof APIError&&e.status===401)setAccount(null);else setAccountError(e);}
    finally{setChecking(false);}
  },[]);
  useEffect(()=>{
    void checkAccount();
    void request<ProductConfiguration>("/api/account/configuration").then(setConfiguration).catch(()=>{});
    const query=new URLSearchParams(window.location.search);
    if(query.get("token")&&["verify_email","reset_password"].includes(query.get("action")||"")){
      setChallenge({action:query.get("action")!,token:query.get("token")!});
      query.delete("token");query.delete("action");
      window.history.replaceState(null,"",window.location.pathname+"?"+query);
    }
  },[checkAccount]);
  function commitNavigation(next:View){
    if(next===view)return;
    setView(next);setError(null);
    const query=new URLSearchParams(window.location.search);query.set("view",next);
    for(const key of ["q","city","workplace","category","sort"])query.delete(key);
    window.history.pushState(null,"",window.location.pathname+"?"+query);
  }
  function navigate(next:View){if(dirty.current){setLeaveTo(next);return;}commitNavigation(next);}
  useEffect(()=>{
    const pop=()=>{
      const next=parseView(new URLSearchParams(window.location.search).get("view"));
      if(dirty.current){setLeaveTo(next);window.history.pushState(null,"","?view="+view);}else setView(next);
    };
    window.addEventListener("popstate",pop);return()=>window.removeEventListener("popstate",pop);
  },[view]);
  function updateAccount(user:Account|null){
    const changed=account?.id!==user?.id;
    setAccount(user);setAccountError(null);setChecking(false);
    if(changed){dirty.current=false;commitNavigation(user?(user.onboarding_complete?"feed":"profile"):"feed");}
  }
  async function signOut(){
    if(dirty.current){setLeaveTo("logout");return;}
    setBusy(true);setError(null);
    try{await request("/api/account/logout",{method:"POST"});updateAccount(null);}
    catch(e){setError(e);}finally{setBusy(false);}
  }
  async function changeLanguage(next:Locale){
    if(account)try{await request("/api/me/locale",{method:"POST",body:JSON.stringify({locale:next})});}catch{/* The local preference remains saved. */}
  }
  const nav=[
    {id:"feed",label:t("შესაძლებლობები","Opportunities"),icon:"search"},
    {id:"profile",label:t("ჩემი პროფილი","My profile"),icon:"user"},
    {id:"notifications",label:t("შეტყობინებები","Notifications"),icon:"bell"},
    {id:"saved",label:t("შენახული","Saved"),icon:"save"},
    {id:"cards",label:t("კვირის ხუთი ბარათი","Weekly five cards"),icon:"cards"},
  ] as const;
  const titles:Record<View,string>={feed:t("იპოვეთ თქვენი შემდეგი შესაძლებლობა","Find your next opportunity"),profile:t("თქვენი პროფილი და სასურველი პირობები","Your profile & preferences"),
    notifications:t("მომავალი შეტყობინებები","Future notifications"),saved:t("შენახული შესაძლებლობები","Saved opportunities"),history:t("არჩევანის ისტორია","Your activity history"),
    cards:t("ხუთი ბარათი. ხუთი გადაწყვეტილება.","Five cards. Five decisions."),account:t("ანგარიშის მართვა","Account settings")};
  function navigationClick(event:React.MouseEvent<HTMLAnchorElement>,next:View){
    if(!event.ctrlKey&&!event.metaKey&&!event.shiftKey&&!event.altKey){event.preventDefault();navigate(next);}
  }
  const privateView=privateViews.includes(view);
  return <>
    <header className="topbar"><Link className="brand" href="/" onClick={event=>navigationClick(event,"feed")}><span className="brand-mark"><Icon name="cards"/></span><span translate="no">CareerCards</span></Link>
      <div className="header-actions"><LanguageSwitch onChange={next=>void changeLanguage(next)}/>
        <div className="session-summary" role="status">{checking?t("ანგარიშის შემოწმება…","Checking account…"):accountError?t("ანგარიშის სტატუსი უცნობია","Account status unavailable"):account?<><span className="session-dot"/>{t("შესული ხართ","Signed in")}<span className="session-email">{account.email}</span></>:t("სტუმარი","Guest")}</div>
        <Button small onClick={()=>navigate(account?"account":"profile")}><Icon name="user"/>{account?t("ჩემი ანგარიში","My account"):t("შესვლა / რეგისტრაცია","Sign in / register")}</Button>
        {account&&<Button small variant="ghost" busy={busy} aria-label={t("ანგარიშიდან გასვლა","Sign out")} onClick={()=>void signOut()}><Icon name="logout"/><span className="desktop-label">{t("გასვლა","Sign out")}</span></Button>}
      </div>
    </header>
    <div className="app-shell"><nav className="side-nav" aria-label={t("მთავარი ნავიგაცია","Main navigation")}>
      {nav.map(item=><Link key={item.id} href={"/?view="+item.id} aria-current={view===item.id?"page":undefined} onClick={event=>navigationClick(event,item.id)}><Icon name={item.icon}/><span>{item.label}</span></Link>)}
      <div className="nav-bottom"><Link href="/?view=account" aria-current={view==="account"?"page":undefined} onClick={event=>navigationClick(event,"account")}><Icon name="settings"/>{t("ანგარიში","Account")}</Link><p>{t("მეტი სიცხადე. თქვენი შემდეგი ნაბიჯი.","A clearer path to your next step.")}</p></div>
    </nav>
    <main id="content" className="workspace-main"><div className="page-header"><h1 ref={heading} tabIndex={-1}>{titles[view]}</h1>{view==="saved"&&<Button small onClick={()=>navigate("history")}>{t("ისტორიის ნახვა","View history")}</Button>}</div>
      {!!accountError&&<Notice error>{t("ანგარიშის მდგომარეობა ვერ შემოწმდა. საჯარო სია კვლავ ხელმისაწვდომია.","Your account status could not be checked. You can still browse public listings.")}<Button small onClick={()=>void checkAccount()}>{t("ხელახლა შემოწმება","Check again")}</Button></Notice>}
      {!!error&&!challenge&&<Notice error>{interfaceError(error,locale)}</Notice>}
      {checking&&privateView?<Notice>{t("ანგარიშის შემოწმება…","Checking account…")}</Notice>:privateView&&!account&&!accountError?<AuthPanel configuration={configuration} onAccount={updateAccount}/>:view==="profile"&&account?<ProfileForm key={account.id} account={account} onAccount={updateAccount} onDirtyChange={onDirtyChange} onFind={()=>navigate("feed")}/>:view==="account"&&account?<AccountPanel account={account} configuration={configuration} onAccount={updateAccount}/>:view==="notifications"&&account?<>
        <NotificationSettings key={account.id} account={account} configuration={configuration} onAccount={updateAccount} onDirtyChange={onDirtyChange} onProfile={()=>navigate("profile")} onAccountSettings={()=>navigate("account")}/>
        <NotificationInbox key={account.id+":"+account.context_version}/>
      </>:view==="cards"?<>
        <p>{t("განიხილეთ ხუთი სამსახური ან სტაჟირება. არჩევანი ინახება; ორიგინალის გახსნა განაცხადის გაგზავნას არ ნიშნავს.","Review five jobs or internships. Choices are saved; opening a listing does not submit an application.")}</p>
        <p className="note">{t("ინახება შემთხვევითი ბრაუზერის ID, არჩევანი და სერვერზე გაზომილი დრო; განსაზღვრული მოქმედებები იგზავნება PostHog-ში.","A random browser ID, choices and server-measured time are stored; defined events are sent to PostHog.")} <a href="/privacy">{t("კონფიდენციალურობა","Privacy")}</a></p>
        {cardError?<Notice error>{serviceText(cardError)}</Notice>:cardSet?<StudentCardSet set={cardSet} source={source}/>:<Empty title={t("ამ კვირის ხუთეული ჯერ არ გამოქვეყნებულა","This week's five cards are not published yet")}><p>{t("მანამდე სხვა შესაძლებლობებიც შეგიძლიათ დაათვალიეროთ.","You can browse other opportunities in the meantime.")}</p><Button onClick={()=>navigate("feed")}>{t("შესაძლებლობების ნახვა","Browse opportunities")}</Button></Empty>}
      </>:["feed","saved","history"].includes(view)&&(!privateView||account)?<SearchWorkspace key={view+":"+(account?.id||"guest")+":"+account?.context_version} view={view as "feed"|"saved"|"history"} account={account} ready={!checking} onNavigate={navigate}/>:null}
      <footer className="site-footer"><span translate="no">CareerCards</span> · {t("სტუდენტური პროექტი","Student project")}<a href="/privacy">{t("მონაცემები და კონფიდენციალურობა","Data & privacy")}</a><a href="/admin">{t("კურატორის სივრცე","Curator workspace")}</a></footer>
    </main></div>
    <Modal open={!!leaveTo} title={t("ცვლილებები ჯერ არ შენახულა","You have unsaved changes")} onClose={()=>setLeaveTo(null)}><p>{t("დარჩით გვერდზე ცვლილებების შესანახად, ან გააგრძელეთ მათი გაუქმებით.","Stay to save your changes, or continue and discard them.")}</p><div className="actions"><Button variant="primary" onClick={()=>setLeaveTo(null)}>{t("გვერდზე დარჩენა","Stay on page")}</Button><Button onClick={()=>{const next=leaveTo;setLeaveTo(null);dirty.current=false;if(next==="logout")void signOut();else if(next)commitNavigation(next);}}>{t("ცვლილებების გაუქმება და გაგრძელება","Discard changes & continue")}</Button></div></Modal>
    <Modal open={!!challenge} title={challenge?.action==="reset_password"?t("ახალი პაროლი","New password"):t("ელფოსტის დადასტურება","Verify email")} onClose={()=>setChallenge(null)}><form className="stack" onSubmit={async event=>{
      event.preventDefault();if(!challenge)return;setBusy(true);setError(null);
      try{await request("/api/account/"+(challenge.action==="reset_password"?"reset-password":"verify-email"),{method:"POST",body:JSON.stringify({token:challenge.token,...(challenge.action==="reset_password"?{password}:{})})});setChallenge(null);await checkAccount();navigate("account");}
      catch(e){setError(e);}finally{setBusy(false);}
    }}>{challenge?.action==="reset_password"&&<Field label={t("ახალი პაროლი, მინიმუმ 10 სიმბოლო","New password, at least 10 characters")}><input type="password" name="new_password" minLength={10} maxLength={128} required autoComplete="new-password" value={password} onChange={event=>setPassword(event.target.value)}/></Field>}
      {!!error&&<Notice error>{interfaceError(error,locale)}</Notice>}<Button type="submit" variant="primary" busy={busy}>{challenge?.action==="reset_password"?t("პაროლის შეცვლა","Change password"):t("ელფოსტის დადასტურება","Verify email")}</Button></form></Modal>
  </>;
}
