"use client";

import { useLocale } from "@/lib/locale";
import { categoryLabel, formatDate, OpportunityItem, workplaceLabel } from "@/lib/platform";
import { Button, Icon } from "./ui";

export function OpportunityCard({item, pending, onDetail, onSave, onDismiss}: {
  item: OpportunityItem; pending: boolean; onDetail: () => void; onSave: () => void; onDismiss: () => void;
}) {
  const {locale, t, serviceText} = useLocale();
  return <article className="opportunity-row">
    <div className="opportunity-heading"><div><p className="opportunity-kind">{categoryLabel(item.data.category,locale)} · {workplaceLabel(item.data.workplace,locale)}</p>
      <h2><button className="opportunity-title" onClick={onDetail}>{item.data.title}</button></h2><p className="organization">{item.data.organization || t("ორგანიზაცია დაუზუსტებელია", "Organization not stated")}{item.data.city && ` · ${item.data.city}`}</p>
    </div>{item.state.saved && <span className="state-label"><Icon name="check" />{t("შენახულია", "Saved")}</span>}</div>
    <OpportunityFacts item={item} />
    {item.match.reasons[0] && <p className="match-reason"><Icon name="check" />{serviceText(item.match.reasons[0])}</p>}
    {item.data.student_eligibility === "unknown" && <p className="note">{t("სტუდენტის დასაშვებობა წყაროში დაზუსტებული არ არის.", "The source does not clarify student eligibility.")}</p>}
    {item.status === "expired" && <p className="note">{t("ამ განცხადების ვადა გასულია.", "This listing has expired.")}</p>}
    <div className="opportunity-footer"><Button onClick={onDetail} busy={pending}>{t("დეტალების ნახვა", "View details")}<Icon name="arrow" /></Button><div className="actions">
      <Button small onClick={onSave} busy={pending} aria-pressed={item.state.saved} aria-label={item.state.saved ? t("შენახულიდან ამოღება", "Remove from saved") : t("შენახვა", "Save opportunity")}><Icon name={item.state.saved ? "check" : "save"} />{item.state.saved ? t("შენახულია", "Saved") : t("შენახვა", "Save")}</Button>
      <Button small variant="ghost" onClick={onDismiss} disabled={pending}>{t("გამოტოვება", "Dismiss")}</Button></div></div>
  </article>;
}

export function OpportunityFacts({item, expanded = false}: {item: OpportunityItem; expanded?: boolean}) {
  const {locale, t} = useLocale();
  const d = item.data, learning = d.category === "course" || d.category === "hackathon";
  const facts = [
    [d.category === "hackathon" ? t("პრიზი","Prize") : d.category === "course" ? t("საფასური","Fee") : t("ანაზღაურება","Salary"), d.category === "hackathon" ? d.prize : d.category === "course" ? d.is_free === true ? t("უფასოა","Free") : d.fee : d.salary],
    [t("ბოლო ვადა","Deadline"), d.deadline ? formatDate(d.deadline,locale) : d.deadline_raw ? `${d.deadline_raw} (${t("არასრული თარიღი","incomplete date")})` : null],
    [t("ფორმატი","Work format"), workplaceLabel(d.workplace,locale)], [t("განრიგი","Schedule"), d.schedule],
    ...(expanded ? [[t("მიმართულება","Field"),d.field], [t("სტუდენტები","Students"),d.student_eligibility === "eligible" ? t("წყაროს მიხედვით დაშვებულია","Accepted according to the source") : d.student_eligibility === "ineligible" ? t("წყაროს მოთხოვნას არ შეესაბამება","Not accepted according to the source") : null],
      [t("გამოცდილება","Experience"),d.experience],[t("გამოქვეყნდა","Published"),formatDate(d.published_date,locale)],[t("ენები","Languages"),d.languages.join(", ")],[t("დასაშვებობის პირობა","Eligibility requirements"),d.eligibility_text],
      ...(learning ? [[t("თემა","Topic"),d.topic],[t("წინაპირობა","Prerequisites"),d.prerequisites],[t("დაწყება","Starts"),formatDate(d.start_date,locale)]] : [])] : []),
  ];
  return <dl className="meta">{facts.map(([label,value]) => <div key={label}><dt>{label}</dt><dd>{value || t("წყაროში არ არის მითითებული", "Not stated in the source")}</dd></div>)}</dl>;
}

export function OpportunityDetails({item}: {item: OpportunityItem}) {
  const {locale, t, serviceText} = useLocale();
  const components: Record<string,string> = {base:t("საწყისი შესაბამისობა","Base relevance"),field:t("მიმართულება","Field"),city:t("ქალაქი","City"),workplace:t("ფორმატი","Work format"),schedule:t("განრიგი","Schedule"),experience:t("გამოცდილება","Experience"),salary:t("ანაზღაურება","Salary"),language:t("ენა","Language"),employer:t("ორგანიზაცია","Employer"),skills:t("უნარები","Skills"),interests:t("ინტერესები","Interests"),feedback:t("უკუკავშირი","Feedback")};
  return <><p>{item.data.organization || t("ორგანიზაცია დაუზუსტებელია", "Organization not stated")}</p><OpportunityFacts item={item} expanded />
    <h3>{t("რატომ მოხვდა თქვენს სიაში?", "Why is this in your list?")}</h3>
    {item.match.reasons.length ? <ul className="fit-list">{item.match.reasons.map(reason => <li key={reason}>{serviceText(reason)}</li>)}</ul> : <p>{t("პირადი შესაბამისობისთვის შეავსეთ პროფილი.", "Complete your profile to see personal match information.")}</p>}
    {!!item.match.caveats.length && <ul className="caveat-list">{item.match.caveats.map(caveat => <li key={caveat}>{serviceText(caveat)}</li>)}</ul>}
    <details><summary>{t("შესაბამისობის ფაქტორები", "Match factors")}</summary><ul className="fit-list">{Object.entries(item.match.components).map(([key,value]) => <li key={key}>{components[key] || key}: {new Intl.NumberFormat(locale === "en" ? "en-GB" : "ka-GE").format(value)}</li>)}</ul></details>
    <h3>{t("განცხადების აღწერა", "Listing description")}</h3><p className="note">{t("ქვემოთ მოცემული ტექსტი წყაროს ენაზეა.", "The text below is in the source's original language.")}</p><p className="detail-text">{item.data.description || t("წყაროში აღწერა არ არის მითითებული.", "The source does not include a description.")}</p>
    <p className="note">{t("პირველად ნანახია", "First seen")}: {formatDate(item.first_seen_at,locale)} · {t("ბოლო შემოწმება", "Last checked")}: {formatDate(item.last_seen_at,locale)}</p>
    <ul className="fit-list">{item.sources.map(source => <li key={source.source_id}><a href={source.url} target="_blank" rel="noopener noreferrer">{source.name}</a> · {formatDate(source.last_seen_at,locale)}</li>)}</ul>
  </>;
}
