"use client";
import { useEffect, useState } from "react";
import { request } from "@/lib/api";
import { useLocale } from "@/lib/locale";
import { OpportunityItem, SummaryResponse } from "@/lib/platform";
import { Button, Icon } from "./ui";

export function VacancySummary({item,compact=false}:{item:OpportunityItem;compact?:boolean}){
  const {locale,t}=useLocale();const [result,setResult]=useState<SummaryResponse|null>(null),[failed,setFailed]=useState(false),[retry,setRetry]=useState(0),[loading,setLoading]=useState(false);
  useEffect(()=>{let active=true;setResult(null);setFailed(false);let timer:ReturnType<typeof setTimeout>;let attempts=0;
    async function load(){setLoading(true);try{const data=await request<SummaryResponse>(`/api/opportunities/${item.id}/summary?language=${locale}`);if(!active)return;setResult(data);
      if(!compact&&data.status==="pending"&&++attempts<4)timer=setTimeout(()=>void load(),4000);
    }catch{if(active)setFailed(true);}finally{if(active)setLoading(false);}}void load();return()=>{active=false;clearTimeout(timer);};
  },[item.id,item.revision,locale,compact,retry]);
  const summary=result?.status==="ready"&&result.language===locale&&result.revision===item.revision?result.summary:null;
  if(compact)return summary?.overview?<p className="summary-preview"><span>{t("AI შეჯამება","AI summary")}</span>{summary.overview.text}</p>:item.data.description?<p className="summary-preview"><span>{t("წყაროს აღწერიდან","From the original listing")}</span>{item.data.description.slice(0,220)}{item.data.description.length>220?"…":""}</p>:null;
  const sections=summary?[
    [t("მოვალეობები","Responsibilities"),summary.responsibilities],[t("მოთხოვნები","Requirements"),summary.requirements],
    [t("სამუშაო პირობები","Working conditions"),summary.conditions],[t("უპირატესობები","Benefits"),summary.benefits],[t("როგორ მიმართოთ","How to apply"),summary.application]
  ] as const:[];
  const missing:Record<string,string>={salary:t("ანაზღაურება","Salary"),schedule:t("განრიგი","Schedule"),location:t("მდებარეობა","Location"),experience:t("გამოცდილება","Experience"),deadline:t("ბოლო ვადა","Deadline")};
  return <section className="vacancy-summary"><div className="summary-heading"><h3>{t("ვაკანსიის შეჯამება","Vacancy summary")}</h3>{!summary&&<Button className="icon-button" small variant="ghost" busy={loading} aria-label={t("შეჯამების მზადყოფნის შემოწმება","Check summary status")} title={t("შეჯამების მზადყოფნის შემოწმება","Check summary status")} onClick={()=>{if(!loading){setLoading(true);setRetry(value=>value+1);}}}>{!loading&&<Icon name="refresh"/>}</Button>}</div>{summary?<><p className="note">{t("AI შეჯამება წყაროს ტექსტზე დაყრდნობით. პირობები ორიგინალზე გადაამოწმეთ.","AI summary based on source text. Verify terms on the original listing.")}</p>{summary.overview&&<p>{summary.overview.text}</p>}{sections.map(([label,items])=>!!items?.length&&<div key={label}><h4>{label}</h4><ul className="fit-list">{items.map((statement,index)=><li key={index}>{statement.text}<details className="source-quote"><summary>{t("წყაროს ამონარიდი","Source excerpt")}</summary><blockquote>{statement.quote}</blockquote></details></li>)}</ul></div>)}{!!summary.missing_information?.length&&<p className="note">{t("წყაროში არ არის მითითებული: ","Not stated in the source: ")}{summary.missing_information.map(key=>missing[key]||key).join(", ")}</p>}</>:<p className="note" role="status">{failed||result?.status==="failed"?t("შეჯამება ვერ ჩაიტვირთა. ორიგინალი აღწერა ხელმისაწვდომია ქვემოთ.","The summary could not load. The original description is available below."):result?.status==="deferred"?t("AI შეჯამება დროებით მიუწვდომელია. ორიგინალი აღწერა ხელმისაწვდომია ქვემოთ.","The AI summary is temporarily unavailable. The original description is below."):t("შეჯამება ჯერ არ არის მზად. შეგიძლიათ ორიგინალი აღწერა წაიკითხოთ.","The summary is not ready yet. You can read the original description.")}</p>}</section>;
}
