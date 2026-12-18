export type Category = "job" | "internship" | "course" | "hackathon";
export const CATEGORY_LABELS: Record<Category, string> = {
  job: "სამსახური", internship: "სტაჟირება", course: "კურსი", hackathon: "ჰაკათონი",
};
export const WORKPLACE_LABELS: Record<string, string> = {
  remote: "დისტანციური", hybrid: "ჰიბრიდული", onsite: "ადგილზე", unknown: "ფორმატი უცნობია",
};
export interface Preferences {
  study_field: string; skills: string[]; experience_years: number | null; student_status: "student" | "graduate" | "other" | "unknown";
  cities: string[]; workplaces: ("remote" | "hybrid" | "onsite")[]; schedule: string; languages: string[];
  salary_min_gel: number | null; preferred_employers: string[]; categories: Category[]; interests: string[];
  hard_constraints: string[]; exploration: boolean; ai_personalization: boolean;
  education?: string; professional_context?: string; career_preferences?: string;
  desired_roles?: string[]; strict_roles?: boolean; excluded_roles?: string[]; excluded_industries?: string[];
  excluded_cities?: string[]; excluded_workplaces?: string[]; cv_ai_consent?: boolean;
  preference_modes?: Partial<Record<"city" | "workplace" | "schedule" | "salary" | "language" | "experience", "unknown" | "any" | "specific">>;
}
export interface NotificationPreferences {
  inbox: boolean; email: boolean; cadence: "instant" | "daily" | "digest"; quiet_start: number; quiet_end: number;
  threshold: number; max_per_day: number; paused: boolean;
  daily_time?: string; timezone?: string;
}
export interface Account {
  id: string; email: string; email_verified: boolean; google_connected: boolean; onboarding_complete: boolean;
  context_version: number; preferences: Preferences; inferred: {dimension: string; value: string; weight: number; event_id: string; occurred_at: string}[];
  locale?: Locale;
  notification_preferences: NotificationPreferences;
}
export interface OpportunityData {
  schema_version: string; category: Category; title: string; organization: string | null; field: string | null;
  city: string | null; workplace: string; schedule: string | null; languages: string[]; skills: string[];
  experience: string | null; experience_years: number | null; student_eligibility: "eligible" | "ineligible" | "unknown";
  eligibility_text: string | null; salary: string | null; salary_min_gel: number | null; fee: string | null;
  is_free: boolean | null; prize: string | null; topic: string | null; prerequisites: string | null;
  published_date: string | null; deadline: string | null; deadline_raw: string | null; deadline_precision: string;
  start_date: string | null; event_end_date: string | null; description: string;
  facts: Record<string, {value: string; evidence_id: string; quote: string}>; review_flags: string[];
}
export interface OpportunityItem {
  id: string; url: string; status: string; authority: string; first_seen_at: string; last_seen_at: string; revision: number;
  data: OpportunityData;
  match: {score: number; components: Record<string, number>; reasons: string[]; caveats: string[]; eligibility: string; excluded: boolean;
    classification?: string; explanation_source?: string; ai_status?: string};
  state: {saved: boolean; dismissed: boolean; opened_at: string | null; reviewed?: boolean};
  sources: {source_id: string; name: string; url: string; last_seen_at: string; source_status: string}[];
}
export interface SearchResult {
  search_id: string; status: "processing" | "completed" | "partial" | "failed" | "context_changed";
  items: OpportunityItem[]; total: number; ai_status: string; candidate_pool_limited: boolean;
  semantic_evaluation_limited?: boolean; no_results_reason?: string;
  sources: {name?: string; last_success_at?: string | null; last_checked_at?: string | null; status?: string}[];
}
export interface CVStatus {
  status: "absent" | "processing" | "ready" | "failed"; id?: string; byte_size?: number;
  media_type?: string; error_category?: string; context_version?: number;
}
export interface SummaryResponse {
  status: "pending" | "ready" | "deferred" | "failed"; language: Locale; revision: number;
  summary: {overview: {text: string; quote: string} | null; responsibilities: {text: string; quote: string}[];
    requirements: {text: string; quote: string}[]; conditions: {text: string; quote: string}[];
    benefits: {text: string; quote: string}[]; application: {text: string; quote: string}[];
    missing_information: string[]} | null;
}
export interface Feed {
  items: OpportunityItem[]; page: number; page_size?:number; total: number; has_more: boolean; last_checked_at: string | null;
  partial_sources: boolean; ai_deferred_until: string | null; candidate_pool_limited: boolean;
  context_version?: number | null; personalized?: boolean;
}
export interface ProductConfiguration {
  google_login: boolean; google_scope: string; ai: boolean;
  email: {transport: string; configured: boolean; missing: string[]; delivery_evidence: string};
  automation?: {recently_active: boolean; last_checked_at: string | null; timezone: string; daily_hour: number};
}
export interface InboxItem {
  id: string; opportunity_id: string; title: string; body: string; read_at: string | null; created_at: string;
  url: string; opportunity_status: string; email_status: string | null;
}
export function formatDate(value: string | null, locale: Locale = "ka") {
  if (!value) return locale === "en" ? "Not stated" : "უცნობია";
  const date = new Date(value.length === 10 ? `${value}T12:00:00+04:00` : value);
  if (!Number.isFinite(date.getTime())) return locale === "en" ? "Not stated" : "უცნობია";
  // Some distributed Chromium builds omit Georgian ICU data. Keep the correct
  // timezone through Intl parts instead of silently displaying English months.
  if (locale === "ka" && !Intl.DateTimeFormat.supportedLocalesOf(["ka-GE"]).length) {
    const parts = new Intl.DateTimeFormat("en-GB", {day:"numeric", month:"numeric", year:"numeric", timeZone:"Asia/Tbilisi"}).formatToParts(date);
    const part = (kind: Intl.DateTimeFormatPartTypes) => parts.find(p => p.type === kind)?.value || "";
    const months = ["იანვ.","თებ.","მარ.","აპრ.","მაი.","ივნ.","ივლ.","აგვ.","სექ.","ოქტ.","ნოე.","დეკ."];
    return [part("day"), months[Number(part("month"))-1], part("year")].join(" ");
  }
  return new Intl.DateTimeFormat(locale === "en" ? "en-GB" : "ka-GE", {day: "numeric", month: "short", year: "numeric", timeZone: "Asia/Tbilisi"}).format(date);
}
export const categoryLabel = (category: Category, locale: Locale) => locale === "ka" ? CATEGORY_LABELS[category] : ({job: "Job", internship: "Internship", course: "Course", hackathon: "Hackathon"})[category];
export const workplaceLabel = (workplace: string, locale: Locale) => locale === "ka" ? WORKPLACE_LABELS[workplace] : ({remote: "Remote", hybrid: "Hybrid", onsite: "On-site", unknown: "Format not stated"} as Record<string, string>)[workplace];
export const splitLabels = (value: string) => value.split(",").map(v => v.trim()).filter(Boolean);
import type { Locale } from "./translations";
