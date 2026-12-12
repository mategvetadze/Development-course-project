"use client";

import { useState } from "react";
import { apiError, apiUrl } from "@/lib/api";

const emptyCard = () => ({
  role: "",
  company: "",
  field: "",
  source: "",
  source_url: "",
  students_ok: "" as boolean | "",
  experience: "",
  hours: "",
  pay: "",
  deadline: "",
});

export type DraftCard = ReturnType<typeof emptyCard>;

export function CuratorForm({ token, initialCards = [] }: { token: string; initialCards?: Partial<DraftCard>[] }) {
  const [cards, setCards] = useState(() =>
    Array.from({ length: 5 }, (_, index) => ({...emptyCard(), ...initialCards[index]}))
  );
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  function update(i: number, key: string, value: string | boolean) {
    setCards((prev) =>
      prev.map((card, idx) => (idx === i ? { ...card, [key]: value } : card))
    );
  }

  async function publish() {
    setBusy(true);
    setMessage("");
    try {
      if (cards.some(card => card.students_ok === "")) throw new Error("ხუთივე ბარათისთვის გადაამოწმეთ სტუდენტების დასაშვებობა. უცნობი პასუხი დასაშვებად არ ითვლება.");
      const res = await fetch(apiUrl("/api/publish"), {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Admin-Token": token,
        },
        body: JSON.stringify({ cards }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(apiError(data, "Publish failed"));
      setMessage(`გამოქვეყნებულია ${data.card_count} ბარათი (ნაკრები ${data.set_id})`);
    } catch (e) {
      setMessage(e instanceof Error ? e.message : "Publish failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section>
      {cards.map((card, i) => (
        <div className="card" key={i}>
          <p className="note">ბარათი {i + 1}</p>
          {(
            [
              ["role", "პოზიცია"],
              ["company", "ორგანიზაცია"],
              ["field", "მიმართულება"],
              ["source", "წყარო"],
              ["source_url", "წყაროს URL"],
              ["experience", "მოთხოვნილი გამოცდილება"],
              ["hours", "განრიგი"],
              ["pay", "ანაზღაურება"],
              ["deadline", "ბოლო ვადა (YYYY-MM-DD)"],
            ] as const
          ).map(([key, label]) => (
            <label key={key} className="field">
              <span className="note">{label}</span>
              <input
                type={key === "deadline" ? "date" : key === "source_url" ? "url" : "text"}
                value={String(card[key])}
                onChange={(e) => update(i, key, e.target.value)}
              />
            </label>
          ))}
          <label className="field">
            სტუდენტების დასაშვებობა
            <select value={card.students_ok === "" ? "" : String(card.students_ok)} onChange={e => update(i, "students_ok", e.target.value === "" ? "" : e.target.value === "true")}>
              <option value="">ჯერ არ გადამიმოწმებია</option><option value="true">წყაროთი დადასტურებულია: დაშვებულია</option><option value="false">წყაროთი დადასტურებულია: არ დაიშვება</option>
            </select>
          </label>
        </div>
      ))}
      <button type="button" className="apply" disabled={busy} onClick={publish}>
        {busy ? "ქვეყნდება…" : "ხუთი ბარათის გამოქვეყნება"}
      </button>
      {message && <p className="note" role="status">{message}</p>}
    </section>
  );
}
