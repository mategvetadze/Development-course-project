"use client";
import { useCallback, useEffect, useRef, useState } from "react";
import { request } from "@/lib/api";
import { useLocale } from "@/lib/locale";
import { Account, CVStatus } from "@/lib/platform";
import { interfaceError } from "@/lib/translations";
import { Button, Field, Icon, Modal, Notice } from "./ui";

export function cvMediaType(file:File) {
  const extension=file.name.toLowerCase().split(".").pop();
  return extension==="pdf"?"application/pdf":extension==="docx"?"application/vnd.openxmlformats-officedocument.wordprocessingml.document":"";
}

export function CVManager({account,onAccount,disabled,file,onFile}: {
  account:Account;onAccount:(user:Account)=>void;disabled:boolean;file:File|null;onFile:(file:File|null)=>void;
}) {
  const {locale,t}=useLocale();
  const [cv,setCV]=useState<CVStatus|null>(null),[busy,setBusy]=useState(false),[checking,setChecking]=useState(false),[error,setError]=useState(""),[confirm,setConfirm]=useState(false);
  const fileInput=useRef<HTMLInputElement>(null),mounted=useRef(true);
  const load=useCallback(async()=>{setChecking(true);try{const status=await request<CVStatus>("/api/me/cv");if(mounted.current)setCV(status);}catch(e){if(mounted.current)setError(interfaceError(e,locale));}finally{if(mounted.current)setChecking(false);}},[locale]);
  useEffect(()=>{mounted.current=true;void load();return()=>{mounted.current=false;};},[load,account.context_version]);
  useEffect(()=>{if(cv?.status!=="processing")return;const timer=setTimeout(()=>void load(),3000);return()=>clearTimeout(timer);},[cv,load]);
  function select(file:File){setError("");
    if(!cvMediaType(file)){setError(t("აირჩიეთ PDF ან DOCX ფაილი.","Choose a PDF or DOCX file."));return;}
    if(file.size>5*1024*1024||!file.size){setError(t("აირჩიეთ არაცარიელი ფაილი, მაქსიმუმ 5 MB.","Choose a non-empty file up to 5 MB."));return;}
    onFile(file);
  }
  return <section className="cv-section form-section" aria-labelledby="cv-title">
    <h2 id="cv-title">{t("CV — სურვილისამებრ","CV — optional")}</h2>
    <p className="note">{t("აირჩიეთ ფაილი და შეინახეთ პროფილთან ერთად. PDF ან DOCX, მაქსიმუმ 5 MB.","Choose a file to save with your profile. PDF or DOCX, up to 5 MB.")}</p>
    {cv&&<p className="save-status" role="status">{cv.status==="ready"?t("CV დამუშავებულია და მზადაა","CV processed and ready"):cv.status==="processing"?t("CV მუშავდება…","Processing CV…"):cv.status==="failed"?t("CV ვერ დამუშავდა","CV processing failed"):t("CV არ არის დამატებული","No CV added")}</p>}
    {cv?.status==="failed"&&<p className="field-error">{cv.error_category==="no_reliable_text_or_ocr_required"?t("ტექსტი ვერ ამოიკითხა. სკანირებული ფაილის ნაცვლად აირჩიეთ ტექსტიანი PDF ან DOCX.","No readable text found. Choose a text-based PDF or DOCX instead of a scan."):cv.error_category==="encrypted_document"?t("ფაილი პაროლითაა დაცული. აირჩიეთ პაროლის გარეშე ასლი.","The file is password protected. Choose an unprotected copy."):t("CV ვერ დამუშავდა. სცადეთ სხვა ფაილი.","The CV could not be processed. Try another file.")}</p>}
    <div className="cv-upload"><Field label={cv&&cv.status!=="absent"?t("CV-ის ჩანაცვლება","Replace CV"):t("CV-ის დამატება","Add CV")}><input ref={fileInput} className="sr-only" tabIndex={-1} type="file" name="cv" accept=".pdf,.docx" disabled={disabled||busy||cv?.status==="processing"} onChange={event=>{const selected=event.target.files?.[0];if(selected)select(selected);event.target.value="";}}/></Field>
      <Button disabled={disabled||busy||cv?.status==="processing"} onClick={()=>fileInput.current?.click()}>{cv&&cv.status!=="absent"?t("სხვა ფაილის არჩევა","Choose replacement file"):t("ფაილის არჩევა","Choose file")}</Button>
      {file&&<><span className="note cv-filename" role="status">{file.name} · {t("შეინახება პროფილთან ერთად","Will save with profile")}</span><Button variant="ghost" disabled={disabled||busy} onClick={()=>onFile(null)}>{t("არჩევის გაუქმება","Clear selection")}</Button></>}
      {cv?.status==="processing"&&<Button className="icon-button" variant="ghost" busy={checking} title={t("CV-ის სტატუსის შემოწმება","Check CV status")} aria-label={t("CV-ის სტატუსის შემოწმება","Check CV status")} onClick={()=>void load()}><Icon name="refresh"/></Button>}
    </div>
    <details className="privacy-details"><summary>{t("როგორ ვიყენებთ CV-ს?","How is your CV used?")}</summary><p className="note">{t("პროფესიული ინფორმაცია შერჩევას ეხმარება. ფაილი დამუშავების შემდეგ აღარ ინახება; ამოკითხული ტექსტი დაშიფრულად ინახება. სკანირებული დოკუმენტის OCR არ არის მხარდაჭერილი. Google Gemini-სთან გაზიარებას ცალკე თანხმობა სჭირდება.","Professional information helps matching. The file is discarded after processing; extracted text is stored encrypted. OCR for scanned documents is not supported. Sharing with Google Gemini requires separate consent.")}</p></details>
    {error&&<Notice error>{error}</Notice>}
    {cv&&cv.status!=="absent"&&<Button small variant="danger" disabled={disabled||busy} onClick={()=>setConfirm(true)}>{t("CV-ის წაშლა","Delete CV")}</Button>}
    <Modal open={confirm} title={t("წაიშალოს CV?","Delete your CV?")} onClose={()=>{if(!busy)setConfirm(false);}}><p>{t("CV-ის ინფორმაცია წაიშლება. პროფილი და წინა შეფასებები შენარჩუნდება.","CV context will be deleted. Your profile and previous feedback will remain.")}</p><div className="actions"><Button disabled={busy} onClick={()=>setConfirm(false)}>{t("გაუქმება","Cancel")}</Button><Button variant="danger" busy={busy} onClick={async()=>{setBusy(true);setError("");try{await request("/api/me/cv",{method:"DELETE"});setCV({status:"absent"});onFile(null);onAccount(await request<Account>("/api/me"));setConfirm(false);}catch(e){setError(interfaceError(e,locale));setConfirm(false);}finally{setBusy(false);}}}>{t("CV-ის წაშლა","Delete CV")}</Button></div></Modal>
  </section>;
}
