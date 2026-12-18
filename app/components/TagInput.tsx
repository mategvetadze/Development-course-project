"use client";

import { useId, useState } from "react";
import { useLocale } from "@/lib/locale";
import { Button, Icon } from "./ui";

// Native datalist keeps suggestions searchable without a second combobox library.
export function TagInput({label, name, values, onChange, options = [], max = 20, hint}: {
  label: string; name: string; values: string[]; onChange: (values: string[]) => void;
  options?: {value: string; label: string}[]; max?: number; hint?: string;
}) {
  const {t} = useLocale();
  const id = useId(), [text,setText] = useState(""), [error,setError] = useState("");
  function add() {
    const selected = options.find(option=>option.label.toLocaleLowerCase()===text.trim().toLocaleLowerCase());
    const value = selected?.value || text.trim();
    if (!value) return;
    if (value.length>120 || /https?:\/\/|[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}|\+?\d[\d ()-]{7,}/.test(value)) {
      setError(t("გამოიყენეთ მოკლე ჩანაწერი, ბმულებისა და კონტაქტების გარეშე.","Use a short label without links or contact details."));return;
    }
    if(values.length>=max){setError(t(`მაქსიმუმ ${max} ჩანაწერი შეგიძლიათ დაამატოთ.`,`You can add up to ${max} items.`));return;}
    if(!values.some(item=>item.toLocaleLowerCase()===value.toLocaleLowerCase()))onChange([...values,value]);
    setText("");setError("");
  }
  return <div className="field tag-field"><label className="field-label" htmlFor={id}>{label}</label>
    <div className="tag-editor"><input id={id} name={name} list={`${id}-options`} value={text} maxLength={120} autoComplete="off"
      aria-describedby={`${id}-hint${error?` ${id}-error`:""}`} aria-invalid={!!error} placeholder={t("აირჩიეთ ან ჩაწერეთ…","Choose or type…")}
      onChange={event=>{setText(event.target.value);setError("");}}
      onKeyDown={event=>{if(event.key==="Enter"&&!event.nativeEvent.isComposing){event.preventDefault();add();}}}
      onBlur={()=>{if(text.trim())add();}}/>
      <Button aria-label={t(`${label}: დამატება`, `Add to ${label}`)} onClick={add}>{t("დამატება","Add")}</Button></div>
    <datalist id={`${id}-options`}>{options.filter(option=>!values.includes(option.value)).map(option=><option key={option.value} value={option.label}/>)}</datalist>
    {!!values.length&&<ul className="tag-list" aria-label={t(`${label}: არჩეული ჩანაწერები`,`Selected ${label}`)}>{values.map(value=><li key={value}><span>{options.find(option=>option.value===value)?.label||value}</span>
      <button type="button" aria-label={t(`${value}: წაშლა`,`Remove ${value}`)} onClick={()=>onChange(values.filter(item=>item!==value))}><Icon name="close"/></button></li>)}</ul>}
    <span id={`${id}-hint`} className="note">{hint||t("დაამატეთ თითო ჩანაწერი Enter-ით ან დამატების ღილაკით.","Add each item with Enter or the Add button.")}</span>
    {error&&<span id={`${id}-error`} className="field-error" role="alert">{error}</span>}
  </div>;
}
