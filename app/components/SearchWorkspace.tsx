"use client";

import { FormEvent, useCallback, useEffect, useRef, useState } from "react";
import { APIError, request } from "@/lib/api";
import { useLocale } from "@/lib/locale";
import { Account, Category, categoryLabel, Feed, formatDate, OpportunityItem, SearchResult, workplaceLabel } from "@/lib/platform";
import { interfaceError } from "@/lib/translations";
import { OpportunityCard, OpportunityDetails } from "./OpportunityView";
import { Button, Empty, Field, Icon, Modal, Notice } from "./ui";

type Filters = {q: string; city: string; workplace: string; category: string; sort: string; explore: boolean};
const DEFAULT: Filters = {q:"",city:"",workplace:"",category:"",sort:"recommended",explore:false};
type Mode = "personal" | "public";
export function SearchWorkspace({view, account, ready, onNavigate, onAccount}: {
  view: "feed" | "saved" | "history"; account: Account | null; ready: boolean;
  onNavigate: (view: "profile" | "notifications" | "feed") => void;
  onAccount:(account:Account)=>void;
}) {
  const {locale,t,serviceText} = useLocale();
  const [filters,setFilters] = useState<Filters>(DEFAULT), [feed,setFeed] = useState<Feed|null>(null);
  const [loading,setLoading] = useState(false), [error,setError] = useState<unknown>(null), [actionError,setActionError] = useState<unknown>(null);
  const [notice,setNotice] = useState<"saved"|"removed"|"feedback"|"original"|null>(null);
  const [selected,setSelected] = useState<OpportunityItem|null>(null), [dismiss,setDismiss] = useState<OpportunityItem|null>(null), [pending,setPending] = useState<string|null>(null);
  const [searchMeta,setSearchMeta]=useState<SearchResult|null>(null),[reason,setReason]=useState("not_interested"),[notes,setNotes]=useState("");
  const generation=useRef(0), inFlight=useRef(false), eventIds=useRef<Record<string,string>>({});
  const trigger=useRef<HTMLElement|null>(null), last=useRef({page:1,filters:DEFAULT,mode:(account?.onboarding_complete?"personal":"public") as Mode});
  const results=useRef<HTMLElement|null>(null),returnToResults=useRef(false);
  useEffect(()=>{
    if(!returnToResults.current)return;
    const frame=requestAnimationFrame(()=>{returnToResults.current=false;(results.current?.querySelector<HTMLElement>(".opportunity-title")||results.current)?.focus();});
    return()=>cancelAnimationFrame(frame);
  },[feed,selected]);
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
  useEffect(()=>{if(!notice)return;const timer=setTimeout(()=>setNotice(null),8000);return()=>clearTimeout(timer);},[notice]);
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
  async function find(){
    if(!account?.onboarding_complete){search();return;}
    const current=++generation.current;setLoading(true);setError(null);setFeed(null);setNotice(null);setSearchMeta(null);
    try{const result=await request<SearchResult>("/api/me/searches",{method:"POST"});if(current!==generation.current)return;
      if(result.status==="context_changed")throw new Error(t("პროფილი ძიებისას შეიცვალა. ხელახლა დაიწყეთ ძიება.","Your profile changed during the search. Start a new search."));
      if(result.status==="failed")throw new Error(t("ძიება ვერ დასრულდა. სცადეთ ხელახლა.","Search could not complete. Try again."));
      setSearchMeta(result);setFilters(DEFAULT);await load(1,DEFAULT,"personal");
    }catch(e){if(current===generation.current){setError(e);setLoading(false);}}
  }
  async function feedback(item:OpportunityItem,action:string,reason?:string,notes?:string){
    if(!account){setSelected(null);setDismiss(null);onNavigate("profile");return;}
    if(inFlight.current)return;inFlight.current=true;setPending(item.id);setActionError(null);
    const key=item.id+":"+action+":"+(reason||"")+":"+(notes||"");const event_id=eventIds.current[key]||=crypto.randomUUID();
    try{
      const result=await request<{state:OpportunityItem['state'];context_version:number}>("/api/opportunities/"+item.id+"/feedback",{method:"POST",body:JSON.stringify({event_id,action,reason:reason||null,notes:notes||null})});delete eventIds.current[key];
      onAccount({...account,context_version:result.context_version});
      const state=result.state;
      setSelected(old=>old?.id===item.id?{...old,state}:old);
      const remove=view==="feed"?!!state.reviewed:view==="saved"?!state.saved:false;
      if(remove&&document.activeElement?.closest(".opportunity-row,dialog"))returnToResults.current=true;
      setFeed(old=>{if(!old)return old;const removed=remove&&old.items.some(row=>row.id===item.id);
        const items=old.items.map(row=>row.id===item.id?{...row,state}:row).filter(row=>!remove||row.id!==item.id);
        return {...old,total:Math.max(0,old.total-(removed?1:0)),page:removed?Math.floor(items.length/(old.page_size||12)):old.page,items};});
      setDismiss(null);setNotes("");setNotice(action==="save"?"saved":action==="unsave"?"removed":action==="open_original"?"original":"feedback");if(remove||action==="dismiss")setSelected(null);
    }catch(e){setActionError(e);}finally{setPending(null);inFlight.current=false;}
  }
  async function detail(item:OpportunityItem){trigger.current=document.activeElement as HTMLElement;setActionError(null);setPending(item.id);try{setSelected(await request<OpportunityItem>("/api/opportunities/"+item.id));}catch(e){setActionError(e);}finally{setPending(null);}}
  const enabled=!!account&&!account.notification_preferences.paused&&(account.notification_preferences.inbox||account.notification_preferences.email);
  const notices={saved:t("შესაძლებლობა შენახულია.","Opportunity saved."),removed:t("შენახულებიდან ამოღებულია.","Removed from saved items."),feedback:t("შეფასება შენახულია.","Feedback saved."),original:t("ორიგინალი გაიხსნა. განაცხადი წყაროს გვერდზე იგზავნება.","Original opened. Applications are submitted on the source website.")};
  return <>
    {view==="feed"&&<div className="discovery-layout"><section className="search-panel" aria-label={t("ვაკანსიების ძიება","Job search")}>
      <p>{account?.onboarding_complete?t("მოძებნეთ ვაკანსიები თქვენი შენახული პროფილისა და კარიერული სურვილების მიხედვით.","Find jobs using your saved profile and career preferences."):t("დაათვალიერეთ ვაკანსიები. პირადი შერჩევისთვის შეავსეთ პროფილი.","Browse jobs, or complete your profile for personal matches.")}</p>
      <div className="actions"><Button variant="primary" busy={loading} disabled={!ready} onClick={()=>void find()}><Icon name="search"/>{loading?t("ვეძებთ…","Finding matches…"):account?.onboarding_complete?t("ვაკანსიების მოძებნა","Find matching jobs"):t("ვაკანსიების ნახვა","Browse jobs")}</Button>
      {!account?.onboarding_complete&&<Button onClick={()=>onNavigate("profile")}>{t("პროფილის შევსება","Complete profile")}</Button>}</div>
    </section><div className="automatic-updates"><Icon name="bell"/><span>{t("ავტომატური შეტყობინებები","Automatic notifications")} · <strong>{enabled?t("ჩართულია","On"):t("გამორთულია","Off")}</strong></span><Button small variant="ghost" onClick={()=>onNavigate("notifications")}>{t("მართვა","Manage")}</Button></div></div>}
    <p className="action-status" role="status" aria-atomic="true">{notice?notices[notice]:""}</p>{!!actionError&&!selected&&!dismiss&&<Notice error>{interfaceError(actionError,locale)}</Notice>}
    <section ref={results} tabIndex={-1} className="results-section" aria-label={t("ძიების შედეგები","Search results")} aria-busy={loading}>
      {view!=="saved"&&(feed?.items.length||view==="history")?<details className="search-filters"><summary>{t("ფილტრები","Filters")}</summary><form className="filter-form" onSubmit={event=>search(event,last.current.mode)}>
        <Field label={t("პოზიცია ან ორგანიზაცია","Role or organization")}><input type="search" name="q" autoComplete="off" maxLength={120} value={filters.q} onChange={e=>setFilters(old=>({...old,q:e.target.value}))} placeholder={t("მოძებნეთ სახელით…","Search by name…")}/></Field>
        <Field label={t("კატეგორია","Category")}><select name="category" value={filters.category} onChange={e=>setFilters(old=>({...old,category:e.target.value}))}><option value="">{t("ყველა არჩეული","All selected")}</option>{(["job","internship","course","hackathon"] as Category[]).map(c=><option key={c} value={c}>{categoryLabel(c,locale)}</option>)}</select></Field>
        <Field label={t("ქალაქი","City")}><input name="city" list="filter-cities" autoComplete="off" maxLength={120} value={filters.city} placeholder={t("ნებისმიერი ქალაქი…","Any city…")} onChange={e=>setFilters(old=>({...old,city:e.target.value}))}/></Field>
        <datalist id="filter-cities">{["Tbilisi","Kutaisi","Batumi","Rustavi","Gori","Zugdidi","Poti","Telavi","Akhaltsikhe"].map(city=><option key={city} value={city}/>)}</datalist>
        <Field label={t("ფორმატი","Work format")}><select name="workplace" value={filters.workplace} onChange={e=>setFilters(old=>({...old,workplace:e.target.value}))}><option value="">{t("ყველა ფორმატი","All formats")}</option>{["remote","hybrid","onsite"].map(w=><option key={w} value={w}>{workplaceLabel(w,locale)}</option>)}</select></Field>
        <Button type="submit" busy={loading} disabled={!ready}>{t("ფილტრების გამოყენება","Apply filters")}</Button>
      </form></details>:null}
      {!!error&&<Notice error>{t("ძიება ვერ დასრულდა. ეს არ ნიშნავს, რომ შესაბამისობები არ არსებობს.","Search could not complete. This does not mean there are no matches.")} <span>{interfaceError(error,locale)}</span> <Button small onClick={()=>view==="feed"?void find():void load(last.current.page,last.current.filters,last.current.mode)}>{t("ხელახლა ცდა","Try again")}</Button>{error instanceof APIError&&error.status===409&&<Button small onClick={()=>onNavigate("profile")}>{t("პროფილის გადახედვა","Review profile")}</Button>}</Notice>}
      {loading&&!feed&&<div className="results-loading" role="status"><span className="button-spinner" aria-hidden="true"/>{t("ვადარებთ განცხადებებს თქვენს პირობებს…","Comparing listings with your preferences…")}<div className="skeleton-line"/><div className="skeleton-line"/></div>}
      {feed&&!error&&<>{view==="feed"&&<div className="results-heading"><h2>{last.current.mode==="personal"?t("თქვენთვის შერჩეული","Selected for you"):t("ხელმისაწვდომი შესაძლებლობები","Available opportunities")} <span className="result-count">{new Intl.NumberFormat(locale).format(feed.total)}</span></h2></div>}
        {view==="feed"&&<p className="note">{feed.last_checked_at?t("შეგროვებული განცხადებები · ბოლო განახლება: ","Collected listings · last update: ")+formatDate(feed.last_checked_at,locale):t("წყაროების განახლება ჯერ არ დაფიქსირებულა.","No source update recorded yet.")}</p>}
        {(feed.partial_sources||searchMeta?.status==="partial")&&view==="feed"&&<Notice>{t("ზოგი წყარო მოძველებულია ან მონაცემები ჯერ არასრულია. შედეგები სრულ ბაზარს არ ასახავს.","Some sources are stale or not fully assessed. Results do not cover the entire market.")}</Notice>}
        {searchMeta&&searchMeta.ai_status!=="ready"&&searchMeta.ai_status!=="disabled"&&<p className="note">{t("AI შეფასება ჯერ არ არის მზად. ნაჩვენებია პროფილის პირობებით შერჩეული შედეგები; თქვენი ტექსტის ყველა ნიუანსი შესაძლოა ჯერ არ იყოს გათვალისწინებული.","AI assessment is not ready. Results use basic matching; some nuances of your career preferences may not yet be assessed.")}</p>}
        {feed.candidate_pool_limited&&<p className="note">{t("სია შეზღუდულია. გამოიყენეთ ფილტრები.","This list is limited. Use filters to narrow your results.")}</p>}
        {view==="feed"&&feed.ai_deferred_until&&<p className="note">{t("AI დროებით მიუწვდომელია; ძირითადი შერჩევა მუშაობს.","AI is temporarily unavailable; basic matching still works.")}</p>}
        {!feed.items.length?<Empty title={view==="saved"?t("ჯერ არაფერი შეგინახავთ","Nothing saved yet"):view==="history"?t("მოქმედებების ისტორია ჯერ ცარიელია","No activity yet"):searchMeta?.status==="partial"?t("ხელმისაწვდომი მონაცემებით შესაბამისობა ვერ მოიძებნა","No matches in the available data"):t("ამ პირობებით შესაბამისობა ჯერ არ არის","No matches for these preferences yet")}><p>{view==="saved"?t("საინტერესო შესაძლებლობაზე დააჭირეთ შენახვას.","Save an interesting opportunity to find it here."):t("სცადეთ სხვა ფილტრები, შეცვალეთ პირობები ან ჩართეთ მომავალი შეტყობინებები.","Try different filters, review your preferences, or enable future updates.")}</p><div className="actions">{view==="saved"?<Button onClick={()=>onNavigate("feed")}>{t("ვაკანსიების მოძებნა","Find jobs")}</Button>:<><Button onClick={()=>onNavigate("profile")}>{t("პროფილის გადახედვა","Review profile")}</Button><Button onClick={()=>onNavigate("notifications")}>{t("მომავალი შეტყობინებები","Future updates")}</Button>{view==="feed"&&<Button onClick={()=>search(undefined,"public")}>{t("საჯარო სიის ნახვა","Browse public listings")}</Button>}</>}</div></Empty>:<div className="opportunity-list">{feed.items.map((item,index)=><OpportunityCard showSummary={view==="feed"&&index<3} showMatch={view==="feed"} onHelpful={()=>void feedback(item,"helpful")} key={item.id} item={item} pending={pending===item.id} onDetail={()=>void detail(item)} onSave={()=>void feedback(item,item.state.saved?"unsave":"save")} onDismiss={()=>{setActionError(null);setReason("not_interested");setNotes("");setDismiss(item);}}/>)}</div>}
        {feed.has_more&&<Button className="load-more" busy={loading} onClick={()=>void load(feed.page+1,last.current.filters,last.current.mode)}>{t("მეტი შესაძლებლობის ნახვა","Load more opportunities")}</Button>}
      </>}
    </section>
    <Modal open={!!selected} title={selected?.data.title||""} onClose={()=>setSelected(null)} returnFocusRef={trigger}>{selected&&<><OpportunityDetails item={selected}/>{!!actionError&&<Notice error>{interfaceError(actionError,locale)}</Notice>}<div className="actions"><a className="button-link button-primary" href={selected.status==="expired"?undefined:selected.url} aria-disabled={selected.status==="expired"} target="_blank" rel="noopener noreferrer" onClick={event=>{if(selected.status==="expired"){event.preventDefault();return;}if(account)void feedback(selected,"open_original");}}>{selected.data.category==="course"||selected.data.category==="hackathon"?t("რეგისტრაციის წყაროს გახსნა","Open registration source"):t("განაცხადის წყაროს გახსნა","Open application source")}<Icon name="arrow"/></a><Button aria-pressed={selected.state.saved} busy={pending===selected.id} onClick={()=>void feedback(selected,selected.state.saved?"unsave":"save")}>{selected.state.saved?t("შენახულიდან ამოღება","Remove from saved"):t("შენახვა","Save")}</Button></div><p className="note">{t("წყაროს გახსნა განაცხადის ან რეგისტრაციის დასრულებას არ ნიშნავს.","Opening the source does not complete an application or registration.")}</p><div className="actions"><Button small variant="ghost" disabled={!!pending} title={t("დადებითი შეფასება — ვაკანსიას არ ინახავს","Positive feedback — does not save the job")} onClick={()=>void feedback(selected,"helpful")}><Icon name="thumb"/>{t("შემეფერება","Suitable")}</Button><Button small variant="ghost" disabled={!!pending} onClick={()=>setDismiss(selected)}><Icon name="close"/>{t("არ მაინტერესებს","Not interested")}</Button>{(selected.state.dismissed||selected.state.reviewed&&!selected.state.saved)&&<Button small disabled={!!pending} onClick={()=>void feedback(selected,"restore")}>{t("რეკომენდაციებში დაბრუნება","Return to recommendations")}</Button>}</div></>}</Modal>
    <Modal open={!!dismiss} title={t("რატომ არ შეგეფერებათ?","Why is this not a match?")} onClose={()=>{if(!pending)setDismiss(null);}}>{!!actionError&&<Notice error>{interfaceError(actionError,locale)}</Notice>}
      <p className="note">{t("ვაკანსია აღარ გამოჩნდება რეკომენდაციებსა და შენახულებში. მიზეზი მომავალ შერჩევას დაეხმარება.","This job will leave recommendations and saved jobs. Your reason can help future matching.")}</p>
      <form className="stack" onSubmit={event=>{event.preventDefault();if(dismiss)void feedback(dismiss,"dismiss",reason,notes);}}>
        <Field label={t("მიზეზი","Reason")}><select name="rejection_reason" value={reason} onChange={e=>setReason(e.target.value)}>{[
          ["not_interested",t("არ მაინტერესებს","Not interested")],["position",t("პოზიცია არ მერგება","Role does not fit")],["industry",t("სფერო არ მაინტერესებს","Industry does not fit")],
          ["location",t("მდებარეობა არ მერგება","Location does not fit")],["workplace",t("სამუშაო ფორმატი არ მერგება","Work format does not fit")],["hours",t("განრიგი არ მერგება","Schedule does not fit")],
          ["pay",t("ანაზღაურება არ მერგება","Salary does not fit")],["experience",t("გამოცდილების მოთხოვნა არ მერგება","Experience requirement does not fit")],["not_eligible",t("მოთხოვნებს ვერ ვაკმაყოფილებ","Not eligible")],["other",t("სხვა","Other")]
        ].map(([value,label])=><option key={value} value={value}>{label}</option>)}</select></Field>
        <Field label={t("დამატებითი კომენტარი — სურვილისამებრ","Additional note — optional")}><textarea name="feedback_notes" maxLength={1000} rows={3} value={notes} onChange={e=>setNotes(e.target.value)}/></Field>
        <div className="actions"><Button type="submit" variant="primary" busy={pending===dismiss?.id}>{t("არ მაინტერესებს","Not interested")}</Button><Button disabled={!!pending} onClick={()=>setDismiss(null)}>{t("გაუქმება","Cancel")}</Button></div>
      </form></Modal>
  </>;
}
