"use client";
import { InputHTMLAttributes, useState } from "react";
import { useLocale } from "@/lib/locale";
import { Field } from "./ui";

export function PasswordField({label,error,hint,...props}: InputHTMLAttributes<HTMLInputElement>&{label:string;error?:string;hint?:string}) {
  const {t}=useLocale(),[visible,setVisible]=useState(false);
  return <Field label={label} error={error} hint={hint}><PasswordControl {...props} visible={visible} toggle={()=>setVisible(value=>!value)}
    revealLabel={visible?t("პაროლის დამალვა","Hide password"):t("პაროლის ჩვენება","Show password")}/></Field>;
}
function PasswordControl({visible,toggle,revealLabel,...props}:InputHTMLAttributes<HTMLInputElement>&{visible:boolean;toggle:()=>void;revealLabel:string}) {
  return <div className="password-control"><input {...props} type={visible?"text":"password"}/>
    <button type="button" className="password-toggle" aria-label={revealLabel} aria-pressed={visible} onClick={toggle}>
      <svg className="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" aria-hidden="true"><path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>{visible&&<path d="m3 3 18 18"/>}</svg>
    </button></div>;
}
