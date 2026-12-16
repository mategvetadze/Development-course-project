"use client";

import { FormEvent, useCallback, useEffect, useRef, useState } from "react";
import { request } from "@/lib/api";
import { useLocale } from "@/lib/locale";
import { Account, Category, categoryLabel, Feed, formatDate, OpportunityItem, workplaceLabel } from "@/lib/platform";
import { interfaceError } from "@/lib/translations";
import { OpportunityCard, OpportunityDetails } from "./OpportunityView";
import { Button, Empty, Field, Icon, Modal, Notice } from "./ui";

type Filters = {q: string; city: string; workplace: string; category: string; sort: string; explore: boolean};
const DEFAULT: Filters = {q:"",city:"",workplace:"",category:"",sort:"recommended",explore:false};
type Mode = "personal" | "public";
export function SearchWorkspace({view, account, ready, onNavigate}: {
  view: "feed" | "saved" | "history"; account: Account | null; ready: boolean;
  onNavigate: (view: "profile" | "notifications" | "feed") => void;
}) {
  const {locale,t,serviceText} = useLocale();
  const [filters,setFilters] = useState<Filters>(DEFAULT), [feed,setFeed] = useState<Feed|null>(null);
  const [loading,setLoading] = useState(false), [error,setError] = useState<unknown>(null), [actionError,setActionError] = useState<unknown>(null);
  const [notice,setNotice] = useState<"saved"|"removed"|"feedback"|"original"|null>(null);
  const [selected,setSelected] = useState<OpportunityItem|null>(null), [dismiss,setDismiss] = useState<OpportunityItem|null>(null), [pending,setPending] = useState<string|null>(null);
  const generation=useRef(0), inFlight=useRef(false), eventIds=useRef<Record<string,string>>({});
  const trigger=useRef<HTMLElement|null>(null), last=useRef({page:1,filters:DEFAULT,mode:(account?.onboarding_complete?"personal":"public") as Mode});
  const load=useCallback(async(page:number,next:Filters,mode:Mode)=>{
    const current=++generation.current;last.current={page,filters:next,mode};setLoading(true);setError(null);
    if(page===1)setFeed(null);
    const query=new URLSearchParams({page:String(page),q:next.q,sort:next.sort,explore:String(next.explore)});
    for(const key of ["city","workplace","category"] as const)if(next[key])query.set(key,next[key]);
    if(view==="saved")query.set("saved","true");else if(view==="history")query.set("history","true");else if(mode==="personal")query.set("personalized","true");
    try{const data=await request<Feed>("/api/opportunities?"+query);if(current===generation.current)setFeed(old=>page>1&&old?{...data,items:[...old.items,...data.items.filter(item=>!old.items.some(row=>row.id===item.id))]}:data);}
    catch(e){if(current===generation.current)setError(e);}finally{if(current===generation.current)setLoading(false);}
  },[view]);
  const accountId=account?.id;
  useEffect(()=>{
    if(!ready)return;
    const counter=generation;
    const query=new URLSearchParams(window.location.search);
    const restored={...DEFAULT,q:query.get("q")||"",city:query.get("city")||"",workplace:query.get("workplace")||"",category:query.get("category")||"",sort:query.get("sort")||"recommended"};
    setFilters(restored);
    last.current={page:1,filters:restored,mode:accountId?"personal":"public"};
    if(view!=="feed"||!accountId)void load(1,restored,accountId?"personal":"public");
    return()=>{counter.current++;};
  },[ready,accountId,load,view]);
  function search(event?:FormEvent,mode:Mode=account?.onboarding_complete?"personal":"public",next:Filters=filters){
    event?.preventDefault();setNotice(null);
    const query=new URLSearchParams(window.location.search);
    for(const key of ["q","city","workplace","category","sort"] as const){if(next[key])query.set(key,next[key]);else query.delete(key);}
    window.history.replaceState(null,"",window.location.pathname+"?"+query);
    void load(1,{...next},mode);
  }
  async function feedback(item:OpportunityItem,action:string,reason?:string){
    if(!account){setSelected(null);setDismiss(null);onNavigate("profile");return;}
    if(inFlight.current)return;inFlight.current=true;setPending(item.id);setActionError(null);
    const key=item.id+":"+action+":"+(reason||"");const event_id=eventIds.current[key]||=crypto.randomUUID();
    try{
      await request("/api/opportunities/"+item.id+"/feedback",{method:"POST",body:JSON.stringify({event_id,action,reason:reason||null})});delete eventIds.current[key];
      const state={...item.state,...(action==="save"||action==="unsave"?{saved:action==="save"}:{}),...(action==="dismiss"||action==="restore"?{dismissed:action==="dismiss"}:{}),...(action==="open_original"?{opened_at:new Date().toISOString()}:{})};
      setSelected(old=>old?.id===item.id?{...old,state}:old);
      setFeed(old=>old?{...old,items:old.items.map(row=>row.id===item.id?{...row,state}:row).filter(row=>(action!=="dismiss"||view==="history"||row.id!==item.id)&&(action!=="unsave"||view!=="saved"||row.id!==item.id))}:old);
      setDismiss(null);setNotice(action==="save"?"saved":action==="unsave"?"removed":action==="open_original"?"original":"feedback");
    }catch(e){setActionError(e);}finally{setPending(null);inFlight.current=false;}
  }
  async function detail(item:OpportunityItem){trigger.current=document.activeElement as HTMLElement;setActionError(null);setPending(item.id);try{setSelected(await request<OpportunityItem>("/api/opportunities/"+item.id));}catch(e){setActionError(e);}finally{setPending(null);}}
  const enabled=!!account&&!account.notification_preferences.paused&&(account.notification_preferences.inbox||account.notification_preferences.email);
  const notices={saved:t("შესაძლებლობა შენახულია.","Opportunity saved."),removed:t("შენახულებიდან ამოღებულია.","Removed from saved items."),feedback:t("შეფასება შენახულია.","Feedback saved."),original:t("ორიგინალი გაიხსნა. განაცხადი წყაროს გვერდზე იგზავნება.","Original opened. Applications are submitted on the source website.")};
  return <>
    {view==="feed"&&<div className="discovery-layout"><section className="search-panel surface" aria-labelledby="search-title">
      <div className="profile-status"><span><Icon name={account?.onboarding_complete?"check":"user"}/>{account?.onboarding_complete?t("შენახული პროფილით ძიება","Search with your saved profile"):t("საჯარო შესაძლებლობები","Public opportunities")}</span><Button small variant="ghost" onClick={()=>onNavigate("profile")}>{account?.onboarding_complete?t("პროფილის შეცვლა","Edit profile"):t("პროფილის დამატება","Add profile")}</Button></div>
      <h2 id="search-title">{t("რა არის თქვენთვის ხელმისაწვდომი ახლა?","What is available for you now?")}</h2><p>{account?.onboarding_complete?t("შესაბამისობები თქვენი გამოცდილებისა და სასურველი პირობების მიხედვით შეირჩევა.","Find matches using your saved experience and preferences."):t("დაათვალიერეთ საჯარო სია. პირადი შესაბამისობებისთვის შეინახეთ პროფილი.","Browse public listings. Save a profile for personal matches.")}</p>
      {account?.onboarding_complete&&<p className="saved-conditions">{account.preferences.study_field&&<span>{account.preferences.study_field}</span>}{account.preferences.categories.map(c=><span key={c}>{categoryLabel(c,locale)}</span>)}{account.preferences.workplaces.map(w=><span key={w}>{workplaceLabel(w,locale)}</span>)}</p>}
      <Button variant="primary" busy={loading} disabled={!ready} onClick={()=>search()}><Icon name="search"/>{loading?t("ვეძებთ შესაბამისობებს…","Finding matches…"):account?.onboarding_complete?t("შესაბამისი შესაძლებლობების მოძებნა","Find matching opportunities"):t("საჯარო შესაძლებლობების ნახვა","Browse available opportunities")}</Button>
      <p className="note search-explanation">{t("ძიება იყენებს უკვე შეგროვებულ მოქმედ განცხადებებს. წყაროების განახლების დრო შედეგებთან ჩანს.","Search uses collected active listings. Source update information appears with results.")}</p>
    </section><aside className="discovery-aside"><Icon name="bell"/><h2>{t("შემდეგი შესაძლებლობაც არ გამოგრჩეთ","Stay ready for the next opportunity")}</h2><p>{t("მომავალი შესაბამისობები მიიღეთ ავტომატურად, თქვენ მიერ არჩეული სიხშირით.","Receive future matches automatically at a frequency you choose.")}</p><p className="state-label"><Icon name={enabled?"check":"clock"}/>{enabled?t("შენახული არჩევანი: ჩართულია","Saved preference: enabled"):t("ავტომატური შეტყობინებები გამორთულია","Automatic updates are off")}</p><Button onClick={()=>onNavigate("notifications")}>{t("შეტყობინებების მართვა","Manage notifications")}</Button></aside></div>}
    {notice&&<Notice success>{notices[notice]}</Notice>}{!!actionError&&!selected&&!dismiss&&<Notice error>{interfaceError(actionError,locale)}</Notice>}
    <section className="results-section" aria-label={t("ძიების შედეგები","Search results")} aria-busy={loading}>
      <form className="filter-form" onSubmit={event=>search(event,last.current.mode)}>
        <Field label={t("პოზიცია ან ორგანიზაცია","Role or organization")}><input type="search" name="q" autoComplete="off" maxLength={120} value={filters.q} onChange={e=>setFilters(old=>({...old,q:e.target.value}))} placeholder={t("მოძებნეთ სახელით…","Search by name…")}/></Field>
        <Field label={t("კატეგორია","Category")}><select name="category" value={filters.category} onChange={e=>setFilters(old=>({...old,category:e.target.value}))}><option value="">{t("ყველა არჩეული","All selected")}</option>{(["job","internship","course","hackathon"] as Category[]).map(c=><option key={c} value={c}>{categoryLabel(c,locale)}</option>)}</select></Field>
        <Field label={t("ქალაქი","City")}><select name="city" value={filters.city} onChange={e=>setFilters(old=>({...old,city:e.target.value}))}><option value="">{t("ყველა ქალაქი","All cities")}</option><option value="ქუთაისი">{t("ქუთაისი","Kutaisi")}</option><option value="თბილისი">{t("თბილისი","Tbilisi")}</option><option value="ბათუმი">{t("ბათუმი","Batumi")}</option></select></Field>
        <Field label={t("ფორმატი","Work format")}><select name="workplace" value={filters.workplace} onChange={e=>setFilters(old=>({...old,workplace:e.target.value}))}><option value="">{t("ყველა ფორმატი","All formats")}</option>{["remote","hybrid","onsite"].map(w=><option key={w} value={w}>{workplaceLabel(w,locale)}</option>)}</select></Field>
        <Button type="submit" busy={loading} disabled={!ready}>{t("ფილტრების გამოყენება","Apply filters")}</Button>
      </form>
      {!!error&&<Notice error>{t("ძიება ვერ დასრულდა. ეს არ ნიშნავს, რომ შესაბამისობები არ არსებობს.","Search could not complete. This does not mean there are no matches.")} <span>{interfaceError(error,locale)}</span> <Button small onClick={()=>void load(last.current.page,last.current.filters,last.current.mode)}>{t("ხელახლა ცდა","Try again")}</Button></Notice>}
      {loading&&!feed&&<div className="results-loading" role="status"><span className="button-spinner" aria-hidden="true"/>{t("ვადარებთ განცხადებებს თქვენს პირობებს…","Comparing listings with your preferences…")}<div className="skeleton-line"/><div className="skeleton-line"/></div>}
      {!feed&&!loading&&!error&&<Empty title={t("დაიწყეთ ძიება შენახული პირობებით","Start a search with saved preferences")}><p>{t("ინფორმაციის ხელახლა შეყვანა არ დაგჭირდებათ.","You do not need to enter your information again.")}</p></Empty>}
      {feed&&!error&&<><div className="results-heading"><h2>{view==="saved"?t("შენახული სია","Your saved list"):view==="history"?t("თქვენი მოქმედებები","Your activity"):last.current.mode==="personal"?t("თქვენთვის შერჩეული","Selected for you"):t("ხელმისაწვდომი შესაძლებლობები","Available opportunities")} <span className="result-count">{new Intl.NumberFormat(locale).format(feed.total)}</span></h2><Field label={t("დალაგება","Sort by")}><select name="sort" value={filters.sort} onChange={e=>{const next={...filters,sort:e.target.value};setFilters(next);search(undefined,last.current.mode,next);}}><option value="recommended">{t("შესაბამისობით","Relevance")}</option><option value="newest">{t("ახლად დამატებული","Newest")}</option><option value="deadline">{t("უახლოესი ვადა","Nearest deadline")}</option></select></Field></div>
        <p className="note">{feed.last_checked_at?t("წყაროების ბოლო წარმატებული განახლება: ","Last successful source update: ")+formatDate(feed.last_checked_at,locale):t("წყაროების პირველი წარმატებული განახლება ჯერ არ დაფიქსირებულა.","No successful source update has been recorded yet.")}</p>
        {feed.partial_sources&&<Notice>{t("ზოგი წყარო მოგვიანებით განახლდება. მიმდინარე პირობები ორიგინალზე გადაამოწმეთ.","Some sources are awaiting an update. Verify current terms on the original listing.")}</Notice>}
        {feed.candidate_pool_limited&&<p className="note">{t("სია შეზღუდულია. გამოიყენეთ ფილტრები.","This list is limited. Use filters to narrow your results.")}</p>}
        {feed.ai_deferred_until&&<p className="note">{t("AI ახსნა დროებით მიუწვდომელია; ძირითადი შესაბამისობა კვლავ მუშაობს.","AI explanations are temporarily unavailable; basic matching still works.")}</p>}
        {!feed.items.length?<Empty title={view==="saved"?t("ჯერ არაფერი შეგინახავთ","Nothing saved yet"):view==="history"?t("მოქმედებების ისტორია ჯერ ცარიელია","No activity yet"):t("ამ პირობებით შესაბამისობა ჯერ არ არის","No matches for these preferences yet")}><p>{view==="saved"?t("საინტერესო შესაძლებლობაზე დააჭირეთ შენახვას.","Save an interesting opportunity to find it here."):t("სცადეთ სხვა ფილტრები, შეცვალეთ პირობები ან ჩართეთ მომავალი შეტყობინებები.","Try different filters, review your preferences, or enable future updates.")}</p><div className="actions"><Button onClick={()=>onNavigate("profile")}>{t("პროფილის გადახედვა","Review profile")}</Button><Button onClick={()=>onNavigate("notifications")}>{t("მომავალი შეტყობინებები","Future updates")}</Button>{view==="feed"&&<Button onClick={()=>search(undefined,"public")}>{t("საჯარო სიის ნახვა","Browse public listings")}</Button>}</div></Empty>:<div className="opportunity-list">{feed.items.map(item=><OpportunityCard key={item.id} item={item} pending={pending===item.id} onDetail={()=>void detail(item)} onSave={()=>void feedback(item,item.state.saved?"unsave":"save")} onDismiss={()=>{setActionError(null);setDismiss(item);}}/>)}</div>}
        {feed.has_more&&<Button className="load-more" busy={loading} onClick={()=>void load(feed.page+1,last.current.filters,last.current.mode)}>{t("მეტი შესაძლებლობის ნახვა","Load more opportunities")}</Button>}
      </>}
    </section>
    <Modal open={!!selected} title={selected?.data.title||""} onClose={()=>setSelected(null)} returnFocusRef={trigger}>{selected&&<><OpportunityDetails item={selected}/>{!!actionError&&<Notice error>{interfaceError(actionError,locale)}</Notice>}<div className="actions"><Button variant="primary" disabled={selected.status==="expired"} onClick={()=>{window.open(selected.url,"_blank","noopener,noreferrer");if(account)void feedback(selected,"open_original");}}>{selected.data.category==="course"||selected.data.category==="hackathon"?t("რეგისტრაციის წყაროს გახსნა","Open registration source"):t("განაცხადის წყაროს გახსნა","Open application source")}<Icon name="arrow"/></Button><Button aria-pressed={selected.state.saved} busy={pending===selected.id} onClick={()=>void feedback(selected,selected.state.saved?"unsave":"save")}>{selected.state.saved?t("შენახულიდან ამოღება","Remove from saved"):t("შენახვა","Save")}</Button></div><p className="note">{t("წყაროს გახსნა განაცხადის ან რეგისტრაციის დასრულებას არ ნიშნავს.","Opening the source does not complete an application or registration.")}</p><div className="actions"><Button small busy={pending===selected.id} onClick={()=>void feedback(selected,"helpful")}>{t("შესაბამისი იყო","Helpful match")}</Button><Button small onClick={()=>setDismiss(selected)}>{t("არ შემეფერება","Not a match")}</Button>{selected.state.dismissed&&<Button small onClick={()=>void feedback(selected,"restore")}>{t("სიაში დაბრუნება","Restore to list")}</Button>}</div></>}</Modal>
    <Modal open={!!dismiss} title={t("რატომ არ შეგეფერებათ?","Why is this not a match?")} onClose={()=>setDismiss(null)}>{!!actionError&&<Notice error>{interfaceError(actionError,locale)}</Notice>}<p>{t("მიზეზი შესაბამისი პირობის უკეთ გათვალისწინებაში დაგვეხმარება.","Your reason helps improve the relevant preference.")}</p><div className="stack">{[["not_my_field",t("სხვა მიმართულება მაინტერესებს","Different field")],["not_eligible",t("მოთხოვნებს ვერ ვაკმაყოფილებ","Not eligible")],["hours",t("განრიგი არ მერგება","Schedule does not fit")],["pay",t("ანაზღაურება არ მერგება","Salary does not fit")],["not_interested",t("არ მაინტერესებს","Not interested")],["other",t("სხვა მიზეზი","Another reason")]].map(([reason,label])=><Button key={reason} busy={pending===dismiss?.id} onClick={()=>{if(dismiss)void feedback(dismiss,"dismiss",reason);}}>{label}</Button>)}</div></Modal>
  </>;
}
