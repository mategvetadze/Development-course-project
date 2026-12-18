"use client";

import { ButtonHTMLAttributes, cloneElement, forwardRef, InputHTMLAttributes, isValidElement, ReactElement, ReactNode, useEffect, useId, useRef } from "react";
import { useLocale } from "@/lib/locale";

export const Button = forwardRef<HTMLButtonElement, ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "ghost" | "danger"; busy?: boolean; small?: boolean;
}>(function Button({ variant = "secondary", busy, small, children, className = "", disabled, type = "button", ...props }, ref) {
  return <button {...props} ref={ref} type={type} disabled={disabled || busy} aria-busy={busy || undefined}
    className={`button-${variant} ${small ? "button-small" : ""} ${className}`}><span className="button-content">{busy && <span className="button-spinner" aria-hidden="true" />}{children}</span></button>;
});

export function Icon({ name }: { name: "feed" | "cards" | "save" | "bell" | "settings" | "arrow" | "close" | "check" | "search" | "logout" | "user" | "clock" | "info" | "refresh" | "thumb" | "chevron" }) {
  const paths = {
    feed: "M4 4h6v6H4z M14 4h6v6h-6z M4 14h6v6H4z M14 14h6v6h-6z",
    cards: "M7 3h12v15H7z M4 7v14h12", save: "M6 3h12v18l-6-4-6 4z",
    bell: "M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9 M10 21h4",
    settings: "M4 6h16 M4 12h16 M4 18h16 M8 3v6 M16 9v6 M10 15v6",
    arrow: "M6 18 18 6 M6 6h12v12", close: "m6 6 12 12 M18 6 6 18",
    check: "m5 12 4 4L19 6", search: "M21 21l-5-5 M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0",
    logout: "M9 3H4v18h5 M10 12h11 m-5-5 5 5-5 5",
    user: "M16 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0 M4 21v-2a8 8 0 0 1 16 0v2",
    clock: "M12 7v5l3 2 M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0",
    info: "M12 11v6 M12 7v.1 M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0",
    refresh: "M20 7v5h-5 M4 17v-5h5 M6 6a8 8 0 0 1 14 6 M18 18A8 8 0 0 1 4 12",
    thumb: "M7 10v11H3V10z M7 10l5-7h2v7h5a2 2 0 0 1 2 2l-2 7a2 2 0 0 1-2 2H7",
    chevron: "m8 10 4 4 4-4",
  };
  return <svg className="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={paths[name]} /></svg>;
}

export function Modal({ open, title, onClose, children, returnFocusRef }: { open: boolean; title: string; onClose: () => void; children: ReactNode; returnFocusRef?: { current: HTMLElement | null } }) {
  const {t} = useLocale();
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
    <div className="dialog-header"><h2 id={titleId}>{title}</h2><Button variant="ghost" onClick={onClose} aria-label={t("დახურვა", "Close")}><Icon name="close" /></Button></div>
    {children}
  </dialog>;
}

export function Field({ label, hint, error, children }: { label: string; hint?: string; error?: string; children: ReactNode }) {
  const id = useId();
  const child = isValidElement(children) ? children as ReactElement<InputHTMLAttributes<HTMLInputElement>> : null;
  const controlId = child?.props.id || id;
  return <div className="field"><label className="field-label" htmlFor={controlId}>{label}</label>
    {child ? cloneElement(child, {id: controlId, "aria-invalid": error ? true : undefined,
      "aria-describedby": [child.props["aria-describedby"], hint ? `${id}-hint` : "", error ? `${id}-error` : ""].filter(Boolean).join(" ") || undefined}) : children}
    {hint && <span className="note" id={`${id}-hint`}>{hint}</span>}{error && <span className="field-error" id={`${id}-error`}>{error}</span>}</div>;
}

export function Notice({ children, error = false, success = false }: { children: ReactNode; error?: boolean; success?: boolean }) {
  return <div className={`status-box ${error ? "error" : success ? "success" : ""}`} role={error ? "alert" : "status"} aria-atomic="true"><Icon name={success ? "check" : "info"} /><div>{children}</div></div>;
}

export function Empty({ title, children }: { title: string; children: ReactNode }) {
  return <section className="empty"><h2>{title}</h2>{children}</section>;
}

export function Choice({label, description, ...input}: InputHTMLAttributes<HTMLInputElement> & {label: string; description?: string}) {
  const id = useId();
  return <label className={`choice ${input.checked ? "is-selected" : ""} ${input.disabled ? "is-disabled" : ""}`}>
    <input {...input} aria-labelledby={`${id}-label`} aria-describedby={description ? `${id}-description` : undefined} /><span><span className="choice-label" id={`${id}-label`}>{label}</span>{description && <span className="choice-description" id={`${id}-description`}>{description}</span>}</span>
    {input.checked && <Icon name="check" />}
  </label>;
}

export function useUnsavedChanges(dirty: boolean) {
  useEffect(() => {
    if (!dirty) return;
    const warn = (event: BeforeUnloadEvent) => {event.preventDefault(); event.returnValue = "";};
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [dirty]);
}
