export type Locale = "ka" | "en";
export const validLocale = (value: unknown): Locale => value === "en" ? "en" : "ka";

// Interface/service copy only. Original listing facts are never machine-translated
// or replaced with invented facts by this presentation layer.
const serviceMessages: [string, string][] = [
  ["გასაგრძელებლად შედით ანგარიშში", "Sign in to continue."],
  ["პირადი შესაბამისობების სანახავად შედით ანგარიშში", "Sign in to find your personal matches."],
  ["ჯერ შეინახეთ პროფილი და სასურველი პირობები", "Save your profile and preferences first."],
  ["შენახულებისა და ისტორიის სანახავად შედით ანგარიშში", "Sign in to see your saved items and history."],
  ["შეიყვანეთ ელფოსტის სწორი მისამართი", "Enter a valid email address."],
  ["ელფოსტა ან პაროლი არასწორია", "The email or password is incorrect. Check your details and try again."],
  ["ამ მისამართით ანგარიში უკვე არსებობს. სცადეთ შესვლა ან პაროლის აღდგენა", "This email already has an account. Sign in or reset your password."],
  ["პროფილი სხვა ფანჯარაში შეიცვალა. განაახლეთ გვერდი", "Your profile changed in another window. Reload the saved version before trying again."],
  ["ჯერ დაადასტურეთ ელფოსტა ან დაუკავშირეთ Google ანგარიში", "Verify your email or link your Google account first."],
  ["მოთხოვნების ლიმიტი ამოიწურა. სცადეთ მოგვიანებით", "Too many requests. Please try again later."],
  ["მონაცემთა ბაზა ან საჭირო მიგრაცია მიუწვდომელია. სცადეთ ხელახლა", "The service is temporarily unavailable. Please try again."],
  ["ანგარიში აღარ არსებობს", "This account is no longer available. Please sign in again."],
  ["შესაძლებლობა ვერ მოიძებნა", "This opportunity is unavailable. Return to the list and refresh it."],
  ["შეტყობინება ვერ მოიძებნა", "This notification is no longer available."],
  ["ბმული ვადაგასულია ან უკვე გამოყენებულია", "This link has expired or was already used. Request a new link."],
  ["ბმული ვადაგასულია", "This link has expired. Request a new link."],
  ["ბმული არასწორია", "This link is invalid. Check the full link and try again."],
  ["შეიყვანეთ ახალი პაროლი", "Enter your new password."],
  ["ელფოსტის გამგზავნი ჯერ არ არის გამართული. შეგიძლიათ Google-ით შესვლა", "Email verification is unavailable. You can use Google sign-in if offered."],
  ["პაროლის აღდგენის ელფოსტა ჯერ არ არის გამართული", "Password reset email is unavailable. Please try again later."],
  ["Google შესვლისთვის OAuth კონფიგურაცია აკლია", "Google sign-in is unavailable. Use your email and password."],
  ["Google შესვლის სესია არ ემთხვევა", "Your Google sign-in session expired. Start sign-in again."],
  ["Google ანგარიშის გადამოწმება ვერ დასრულდა. სცადეთ ხელახლა", "Google sign-in could not be verified. Please try again."],
  ["ჯერ შედით იმ ანგარიშში, რომლის დაკავშირებაც გსურთ", "First sign in to the account you want to link."],
  ["დაკავშირებისთვის Google-ისა და ანგარიშის ელფოსტა უნდა ემთხვეოდეს", "Your Google email must match your account email to link them."],
  ["ეს ელფოსტა უკვე გამოიყენება. ჯერ პაროლით შედით და შემდეგ დაუკავშირეთ Google", "This email already has an account. Sign in with your password, then link Google."],
  ["Google ანგარიში უკვე დაკავშირებულია", "This Google account is already linked."],
  ["მოთხოვნის წყარო დაუშვებელია", "This request could not be verified. Reload the page and try again."],
  ["საჭიროა დაცული მოთხოვნა", "This request could not be verified. Reload the page and try again."],
  ["დასადასტურებლად ჩაწერეთ RESET", "Type RESET to confirm."],
  ["დასადასტურებლად ჩაწერეთ DELETE", "Type DELETE to confirm."],
  ["შესაბამისობისთვის შეავსეთ პროფილი", "Complete your profile to see how this opportunity fits."],
  ["სტუდენტის დასაშვებობა წყაროში დაზუსტებული არ არის", "The source does not clarify student eligibility."],
  ["წყარო მოქმედ სტუდენტს არ უშვებს", "The source does not accept current students."],
  ["ორგანიზაცია თქვენს სასურველ სიაშია", "An employer on your preferred list"],
  ["თემა თქვენს ინტერესებს ემთხვევა", "The topic matches your interests"],
  ["გათვალისწინებულია თქვენი წინა შეფასებები; მეხსიერების განულება შეგიძლიათ", "Your previous feedback is considered; you can reset it"],
  ["ემთხვევა თქვენს არჩეულ პირობებს", "Matches your saved preferences"],
  ["კვირის ბარათები ვერ ჩაიტვირთა. განაახლეთ გვერდი და სცადეთ ხელახლა.", "The weekly cards could not load. Reload the page and try again."],
  ["ხუთი ბარათის მონაცემები ვერ ჩაიტვირთა", "The five-card set could not load. Please try again."],
];

const fragments: [string, string][] = [
  ["მიმართულება:", "Field:"], ["ქალაქი:", "City:"], ["სამუშაო ფორმატი:", "Work format:"],
  ["განრიგი:", "Schedule:"], ["გამოცდილება:", "Experience:"], ["მინიმალური ანაზღაურება:", "Minimum salary:"],
  ["ენა:", "Language:"], ["უნარები:", "Skills:"], ["ემთხვევა თქვენს არჩევანს", "matches your preferences"],
  ["წყაროში უცნობია", "not stated in the source"], ["არ ემთხვევა აუცილებელ პირობას", "does not meet a required preference"],
];

export function translateServiceText(value: string, locale: Locale) {
  const exact = serviceMessages.find(pair => pair[locale === "en" ? 0 : 1] === value);
  if (exact) return exact[locale === "en" ? 1 : 0];
  let result = value;
  for (const pair of fragments) result = result.replaceAll(pair[locale === "en" ? 0 : 1], pair[locale === "en" ? 1 : 0]);
  return result;
}

export function interfaceError(value: unknown, locale: Locale) {
  const fallback = locale === "en" ? "This request could not be completed. Check your connection and try again." : "მოთხოვნა ვერ შესრულდა. შეამოწმეთ კავშირი და სცადეთ ხელახლა.";
  const original = value instanceof Error ? value.message : typeof value === "string" ? value : "";
  const translated = translateServiceText(original, locale);
  if (!translated || /failed to fetch|fetch failed|networkerror|load failed/i.test(translated)) return fallback;
  if (locale === "en" && /[\u10a0-\u10ff]/.test(translated) && translated === original) return fallback;
  return translated;
}

export function browserLocale(): Locale {
  if (typeof document === "undefined") return "ka";
  return validLocale(document.documentElement.lang);
}
