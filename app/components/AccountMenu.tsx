"use client";

import { useEffect, useId, useRef, useState } from "react";
import { useLocale } from "@/lib/locale";
import { Account } from "@/lib/platform";
import { Button, Icon } from "./ui";

export function AccountMenu({account,busy,onAccount,onSignOut}: {
  account:Account;busy:boolean;onAccount:()=>void;onSignOut:()=>void;
}) {
  const {t}=useLocale(),id=useId();
  const [open,setOpen]=useState(false);
  const root=useRef<HTMLDivElement>(null),trigger=useRef<HTMLButtonElement>(null),menu=useRef<HTMLDivElement>(null);
  const initialFocus=useRef(0);
  function close(restore=false){setOpen(false);if(restore)trigger.current?.focus();}
  useEffect(()=>{
    if(!open)return;
    menu.current?.querySelectorAll<HTMLButtonElement>('[role="menuitem"]')[initialFocus.current]?.focus();
    function outside(event:PointerEvent){if(!root.current?.contains(event.target as Node))setOpen(false);}
    document.addEventListener("pointerdown",outside);return()=>document.removeEventListener("pointerdown",outside);
  },[open]);
  return <div ref={root} className="account-menu" onBlur={event=>{if(!event.currentTarget.contains(event.relatedTarget as Node))close();}} onKeyDown={event=>{
    if(event.key==="Escape"&&open){event.preventDefault();event.stopPropagation();close(true);}
  }}>
    <Button ref={trigger} variant="ghost" className="account-trigger" aria-label={t("ანგარიშის მენიუ","Account menu")} aria-haspopup="menu" aria-expanded={open} aria-controls={open?id:undefined} disabled={busy}
      onClick={()=>{initialFocus.current=0;setOpen(value=>!value);}}
      onKeyDown={event=>{if(event.key==="ArrowDown"||event.key==="ArrowUp"){event.preventDefault();initialFocus.current=event.key==="ArrowUp"?1:0;setOpen(true);}}}>
      <span className="account-avatar" aria-hidden="true">{account.email.slice(0,1).toLocaleUpperCase()}</span><Icon name="chevron"/>
    </Button>
    {open&&<div id={id} ref={menu} role="menu" aria-label={t("ჩემი ანგარიში","My account")} className="account-popover" onKeyDown={event=>{
      const items=Array.from(event.currentTarget.querySelectorAll<HTMLButtonElement>('[role="menuitem"]'));
      const current=items.indexOf(document.activeElement as HTMLButtonElement);
      const next=event.key==="ArrowDown"?(current+1)%items.length:event.key==="ArrowUp"?(current+items.length-1)%items.length:event.key==="Home"?0:event.key==="End"?items.length-1:null;
      if(next!==null){event.preventDefault();items[next]?.focus();}
    }}>
      <p className="account-identity" role="presentation">{account.email}</p>
      <Button role="menuitem" variant="ghost" onClick={()=>{close(true);onAccount();}}><Icon name="user"/>{t("ჩემი ანგარიში","My account")}</Button>
      <Button role="menuitem" variant="ghost" onClick={()=>{close(true);onSignOut();}}><Icon name="logout"/>{t("გასვლა","Sign out")}</Button>
    </div>}
  </div>;
}
