
"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import type { CardSet } from "@/lib/cards";
import { apiError, apiUrl } from "@/lib/api";
import { useLocale } from "@/lib/locale";
import { formatDate } from "@/lib/platform";
import { getPostHog, normalizeSource } from "@/lib/posting-client";

const SKIP_REASONS = [
  "not_my_field",
  "not_eligible",
  "hours",
  "pay",
  "not_interested",
  "other",
] as const;

const REASON_LABELS: Record<(typeof SKIP_REASONS)[number], string> = {
  not_my_field: "ჩემი მიმართულება არ არის",
  not_eligible: "მოთხოვნებს ვერ ვაკმაყოფილებ",
  hours: "განრიგი არ მერგება",
  pay: "ანაზღაურება",
  not_interested: "არ მაინტერესებს",
  other: "სხვა",
};

type Decision = "apply" | "skip";

function anonymousId() {
  const key = "cc_anon";
  try {
    let id = localStorage.getItem(key);
    if (!id) {
      id = crypto.randomUUID();
      localStorage.setItem(key, id);
    }
    return id;
  } catch {
    return crypto.randomUUID();
  }
}

// Timestamps are taken only in effects and click handlers, never during render.
function nowMs() {
  return Date.now();
}

export function StudentCardSet({ set, source }: { set: CardSet; source: string }) {
  const {locale,t,serviceText}=useLocale();
  const reasonEnglish: Record<string,string>={not_my_field:"Different field",not_eligible:"Not eligible",hours:"Schedule does not fit",pay:"Salary does not fit",not_interested:"Not interested",other:"Other"};
  const [choices, setChoices] = useState<Record<string, Decision | null>>({});
  const [skipFor, setSkipFor] = useState<string | null>(null);
  const [pending, setPending] = useState<string | null>(null);
  const [restoring, setRestoring] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [summary, setSummary] = useState<
    { role: string; deadline: string; source_url: string }[] | null
  >(null);

  const anon = useRef("");
  const inFlight = useRef(false);
  const opened = useRef(false);
  const analytics = useRef<{ environment: string; is_internal: boolean } | null>(null);
  const sessionStart = useRef<Promise<void> | null>(null);
  const viewed = useRef<Set<string>>(new Set());
  const viewedAt = useRef<Record<string, number>>({});
  const firstViewAt = useRef<number | null>(null);
  const cardEls = useRef<Record<string, HTMLElement | null>>({});

  const startSession = useCallback(() => {
    if (!sessionStart.current) {
      sessionStart.current = (async () => {
        const res = await fetch(apiUrl(`/api/sets/${set.id}/start`), {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ anonymous_id: anon.current }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(apiError(data, "Could not start this set. Please try again."));
        analytics.current = data.analytics;
      })().catch((error) => {
        sessionStart.current = null;
        throw error;
      });
    }
    return sessionStart.current;
  }, [set.id]);

  // A reload must display the first decisions already accepted by the server.
  useEffect(() => {
    let cancelled = false;
    if (!anon.current) anon.current = anonymousId();
    try {
      const saved = Number(localStorage.getItem(`cc_first_view:${set.id}:${anon.current}`));
      if (saved > 0 && saved <= nowMs()) firstViewAt.current = saved;
    } catch { /* Storage can be unavailable in private browsing. */ }
    setRestoring(true);
    async function restore() {
      try {
        const res = await fetch(apiUrl(`/api/sets/${set.id}/decisions?anonymous_id=${encodeURIComponent(anon.current)}`),
          { cache: "no-store" });
        const data = await res.json();
        if (!res.ok) throw new Error(apiError(data, "Could not load saved decisions."));
        if (cancelled) return;
        if (data.metric_anonymous_id) {
          anon.current = data.metric_anonymous_id;
          try { localStorage.setItem("cc_anon", anon.current); } catch { /* Server identity remains authoritative. */ }
        }
        setChoices(data.choices);
        setSummary(data.summary);
        analytics.current = data.analytics;
        if (data.session_exists) sessionStart.current = Promise.resolve();
        if (!opened.current) {
          opened.current = true;
          const ph = getPostHog(anon.current);
          ph?.capture("student_opens_card_set", {
            set_id: set.id, source: normalizeSource(source), ...data.analytics,
          });
        }
        setRestoring(false);
      } catch (e) {
        if (!cancelled) setError(`${e instanceof Error ? e.message : "Could not load saved decisions."} Reload to retry.`);
      }
    }
    void restore();
    return () => { cancelled = true; };
  }, [set.id, source]);

  // student_views_card: once per card, when half of it is on screen.
  useEffect(() => {
    if (summary || restoring) return;
    let disposed = false;
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (!entry.isIntersecting || entry.intersectionRatio < 0.5) continue;
          const id = (entry.target as HTMLElement).dataset.cardId;
          const card = set.cards.find((c) => c.id === id);
          if (!card || viewed.current.has(card.id)) continue;
          // Persist session start before emitting a view. This also gives the
          // browser event the same environment/internal filter as server events.
          viewed.current.add(card.id);
          const now = nowMs();
          viewedAt.current[card.id] = now;
          if (firstViewAt.current === null) {
            firstViewAt.current = now;
            try {
              localStorage.setItem(`cc_first_view:${set.id}:${anon.current}`, String(now));
            } catch { /* Keep the in-memory timestamp when storage is unavailable. */ }
          }
          void startSession().then(() => {
            getPostHog(anon.current)?.capture("student_views_card", {
              set_id: set.id,
              card_id: card.id,
              position: card.position,
              ...(analytics.current ?? {}),
            });
          }).catch(() => {
            viewed.current.delete(card.id); // allow a later viewing attempt
            if (!disposed) setError("Could not start this set. Reload to retry.");
          });
        }
      },
      { threshold: 0.5 },
    );
    for (const el of Object.values(cardEls.current)) if (el) observer.observe(el);
    return () => { disposed = true; observer.disconnect(); };
  }, [set, summary, restoring, startSession]);

  async function decide(cardId: string, decision: Decision, skip_reason?: string) {
    if (restoring || inFlight.current || choices[cardId]) return; // no double taps
    const card = set.cards.find((c) => c.id === cardId);
    if (!card) return;
    inFlight.current = true;

    setPending(cardId);
    setError(null);
    const now = nowMs();
    try {
      // Open BEFORE either network wait; iPhones block tabs opened after a wait.
      if (decision === "apply" && card.source_url) {
        window.open(card.source_url, "_blank", "noopener,noreferrer");
      }
      await startSession();
      const res = await fetch(apiUrl("/api/decide"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          set_id: set.id,
          card_id: cardId,
          position: card.position,
          decision,
          skip_reason: skip_reason || null,
          ms_on_card: viewedAt.current[cardId] ? Math.max(0, now - viewedAt.current[cardId]) : null,
          anonymous_id: anon.current || anonymousId(),
          ms_total: firstViewAt.current ? Math.max(0, now - firstViewAt.current) : null,
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setError(apiError(data, "Could not save. Check your connection and tap again."));
        return;
      }
      setChoices((prev) => ({ ...prev, [cardId]: data.decision }));
      setSkipFor(null);
      if (data.summary) setSummary(data.summary);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not save. Check your connection and tap again.");
    } finally {
      inFlight.current = false;
      setPending(null);
    }
  }

  return (
    <section>
      <div className="progress" aria-label={t("შენახულია ","Saved ")+Object.keys(choices).length+t(" გადაწყვეტილება ხუთიდან"," decisions out of five")}>{set.cards.map(card => <span key={card.id} data-done={!!choices[card.id]} />)}</div>
      {restoring && !error && <p className="note" role="status">{t("შენახული არჩევანი იტვირთება…","Restoring saved choices…")}</p>}
      {error && (
        <p className="note error" role="alert">
          {serviceText(error).replace("Could not start this set. Reload to retry.",t("ნაკრები ვერ დაიწყო. განაახლეთ გვერდი.","Could not start this set. Reload to retry.")).replace("Could not save. Check your connection and tap again.",t("შენახვა ვერ მოხერხდა. შეამოწმეთ კავშირი და სცადეთ ხელახლა.","Could not save. Check your connection and tap again.")).replace(" Reload to retry.",t(" განაახლეთ გვერდი და სცადეთ ხელახლა."," Reload to retry."))}
        </p>
      )}

      {set.cards.map((card) => {
        const choice = choices[card.id];
        return (
          <article
            className="card"
            key={card.id}
            data-card-id={card.id}
            ref={(el) => {
              cardEls.current[card.id] = el;
            }}
          >
            <p className="note">
              {card.position}/5 · {card.source} · {card.field}
            </p>
            <h2>{card.role}</h2>
            <p>{card.company}</p>
            <div className="meta">
              <div>
                <strong>{t("სტუდენტები","Students")}</strong>
                <div>{card.students_ok ? t("დაშვებულია","Accepted") : t("არ დაიშვება","Not accepted")}</div>
              </div>
              <div>
                <strong>{t("გამოცდილება","Experience")}</strong>
                <div>{card.experience}</div>
              </div>
              <div>
                <strong>{t("განრიგი","Schedule")}</strong>
                <div>{card.hours}</div>
              </div>
              <div>
                <strong>{t("ანაზღაურება","Salary")}</strong>
                <div>{card.pay?.trim() ? card.pay : t("წყაროში არ არის მითითებული","Not stated in the source")}</div>
              </div>
              <div>
                <strong>{t("ბოლო ვადა","Deadline")}</strong>
                <div>{formatDate(card.deadline,locale)}</div>
              </div>
            </div>
            {choice ? (
              <p className="note">{choice === "apply" ? t("ორიგინალი გაიხსნა","Original opened") : t("გამოტოვებულია","Skipped")}</p>
            ) : (
              <div className="actions">
                <button
                  type="button"
                  className="skip"
                  disabled={restoring || !!pending}
                  onClick={() => setSkipFor(card.id)}
                >
                  {t("გამოტოვება","Skip")}
                </button>
                <button
                  type="button"
                  className="apply"
                  disabled={restoring || !!pending}
                  onClick={() => decide(card.id, "apply")}
                >
                  {pending === card.id ? t("ინახება…","Saving…") : t("ორიგინალის გახსნა","Open original")}
                </button>
              </div>
            )}
            {skipFor === card.id && !choice && (
              <div className="section-seam">
                <p className="note">{t("რატომ ტოვებთ?","Why are you skipping?")}</p>
                <div className="actions">
                  {SKIP_REASONS.map((reason) => (
                    <button
                      key={reason}
                      type="button"
                      className="skip"
                      disabled={restoring || !!pending}
                      onClick={() => decide(card.id, "skip", reason)}
                    >
                      {locale === "en" ? reasonEnglish[reason] : REASON_LABELS[reason]}
                    </button>
                  ))}
                </div>
              </div>
            )}
          </article>
        );
      })}

      {summary && (
        <section className="card">
          <h2>{t("თქვენი არჩეული შესაძლებლობები","Your selected opportunities")}</h2>
          {summary.length === 0 ? (
            <p>{t("ხუთივე ბარათი გამოტოვეთ. მიზეზები შენახულია. ახალი შესაძლებლობებისთვის რეკომენდაციებს გადახედეთ.","You skipped all five cards. Your reasons are saved. Browse recommendations for more opportunities.")}</p>
          ) : (
            <ul>
              {summary.map((row) => (
                <li key={row.source_url}>
                  <a href={row.source_url} target="_blank" rel="noreferrer">
                    {row.role}
                  </a>{" "}
                  · {t("ბოლო ვადა","Deadline")} {formatDate(row.deadline,locale)}
                </li>
              ))}
            </ul>
          )}
        </section>
      )}
    </section>
  );
}
