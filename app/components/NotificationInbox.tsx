"use client";
import { useCallback, useEffect, useRef, useState } from "react";
import { request } from "@/lib/api";
import { useLocale } from "@/lib/locale";
import { formatDate, InboxItem } from "@/lib/platform";
import { interfaceError } from "@/lib/translations";
import { Button, Empty, Notice } from "./ui";

export function NotificationInbox() {
  const {locale,t,serviceText}=useLocale();
  const [items,setItems]=useState<InboxItem[]>([]),[busy,setBusy]=useState(false),[error,setError]=useState<unknown>(null);
  const [page,setPage]=useState(1),[more,setMore]=useState(false);
  const generation=useRef(0);
  const load=useCallback(async(next=1)=>{
    const current=++generation.current;setBusy(true);setError(null);
    try{const data=await request<{items:InboxItem[];has_more:boolean}>("/api/me/notifications?page="+next);if(current===generation.current){setItems(old=>next===1?data.items:[...old,...data.items]);setMore(data.has_more);setPage(next);}}
    catch(e){if(current===generation.current)setError(e);}finally{if(current===generation.current)setBusy(false);}
  },[]);
  useEffect(()=>{const counter=generation;void load();return()=>{counter.current++;};},[load]);
  return <section className="inbox-section" aria-busy={busy}><div className="section-heading"><h2>{t("მიღებული შეტყობინებები","Your inbox")}</h2><Button small busy={busy} onClick={()=>void load()}>{t("განახლება","Refresh")}</Button></div>
    {error?<Notice error>{interfaceError(error,locale)} <Button small onClick={()=>void load()}>{t("ხელახლა ცდა","Try again")}</Button></Notice>:busy&&!items.length?<Notice>{t("იტვირთება…","Loading…")}</Notice>:!items.length?<Empty title={t("ახალი შეტყობინება ჯერ არ არის","No new updates yet")}><p>{t("ახალი შესაბამისობები აქ შენახული სიხშირის მიხედვით გამოჩნდება.","New matches appear here according to your saved frequency.")}</p></Empty>:items.map(item=><article className="inbox-row" key={item.id}><div><h3><a href={item.url} target="_blank" rel="noopener noreferrer">{item.title}</a></h3><p>{serviceText(item.body)}</p><span className="note">{formatDate(item.created_at,locale)}</span></div>{!item.read_at&&<Button small onClick={async()=>{try{await request("/api/me/notifications/"+item.id+"/read",{method:"POST"});setItems(old=>old.map(row=>row.id===item.id?{...row,read_at:new Date().toISOString()}:row));}catch(e){setError(e);}}}>{t("წაკითხულად მონიშვნა","Mark as read")}</Button>}</article>)}
    {more&&<Button busy={busy} onClick={()=>void load(page+1)}>{t("მეტის ნახვა","Load more")}</Button>}
  </section>;
}
