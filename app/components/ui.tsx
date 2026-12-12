"use client";

import { ButtonHTMLAttributes, forwardRef, ReactNode, useEffect, useId, useRef } from "react";

export const Button = forwardRef<HTMLButtonElement, ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "ghost" | "danger"; busy?: boolean; small?: boolean;
}>(function Button({ variant = "secondary", busy, small, children, className = "", disabled, type = "button", ...props }, ref) {
  return <button {...props} ref={ref} type={type} disabled={disabled || busy} aria-busy={busy || undefined}
    className={`button-${variant} ${small ? "button-small" : ""} ${className}`}><span className="button-content">{children}</span></button>;
});

export function Icon({ name }: { name: "feed" | "cards" | "save" | "bell" | "settings" | "arrow" | "close" | "check" | "search" | "logout" }) {
  const paths = {
    feed: "M4 4h6v6H4z M14 4h6v6h-6z M4 14h6v6H4z M14 14h6v6h-6z",
    cards: "M7 3h12v15H7z M4 7v14h12", save: "M6 3h12v18l-6-4-6 4z",
    bell: "M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9 M10 21h4",
    settings: "M4 6h16 M4 12h16 M4 18h16 M8 3v6 M16 9v6 M10 15v6",
    arrow: "M6 18 18 6 M6 6h12v12", close: "m6 6 12 12 M18 6 6 18",
    check: "m5 12 4 4L19 6", search: "M21 21l-5-5 M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0",
    logout: "M9 3H4v18h5 M10 12h11 m-5-5 5 5-5 5",
  };
  return <svg className="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={paths[name]} /></svg>;
}

export function Modal({ open, title, onClose, children, returnFocusRef }: { open: boolean; title: string; onClose: () => void; children: ReactNode; returnFocusRef?: { current: HTMLElement | null } }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const titleId = useId();
  useEffect(() => {
    if (!open) return;
    const previous = returnFocusRef?.current || document.activeElement as HTMLElement | null;
    const element = dialog.current;
    element?.showModal();
    return () => { element?.close(); previous?.focus(); };
  }, [open, returnFocusRef]);
  if (!open) return null;
  return <dialog ref={dialog} aria-modal="true" aria-labelledby={titleId} onCancel={event => { event.preventDefault(); onClose(); }}>
    <div className="dialog-header"><h2 id={titleId}>{title}</h2><Button variant="ghost" onClick={onClose} aria-label="დახურვა"><Icon name="close" /></Button></div>
    {children}
  </dialog>;
}

export function Field({ label, hint, children }: { label: string; hint?: string; children: ReactNode }) {
  return <label className="field"><span>{label}</span>{children}{hint && <span className="note">{hint}</span>}</label>;
}

export function Notice({ children, error = false }: { children: ReactNode; error?: boolean }) {
  return <div className={`status-box ${error ? "error" : ""}`} role={error ? "alert" : "status"}>{children}</div>;
}

export function Empty({ title, children }: { title: string; children: ReactNode }) {
  return <section className="empty"><h2>{title}</h2>{children}</section>;
}
