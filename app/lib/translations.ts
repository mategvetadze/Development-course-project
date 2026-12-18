export type Locale = "ka" | "en";
export const validLocale = (value: unknown): Locale => value === "en" ? "en" : "ka";

// Interface/service copy only. Original listing facts are never machine-translated
// or replaced with invented facts by this presentation layer.
const serviceMessages: [string, string][] = [
  ["გამოცდილების მოთხოვნა წყაროში უცნობია", "The source does not state the experience requirement."],
  ["გამოცდილების აუცილებელი პირობის შესაფასებლად პროფილში მონაცემი აკლია", "Add your experience to assess this required condition."],
  ["თავისუფალი ტექსტის სრული შესაბამისობა სემანტიკურ შეფასებას საჭიროებს", "The full meaning of your preferences still needs AI assessment."],
  ["CV-ში ხსენება ცოდნის დონეს არ ადასტურებს", "A mention in your CV does not establish proficiency."],
  ["CV-ის პროფესიული ტექსტი უკავშირდება ვაკანსიის სათაურს", "Professional context in your CV relates to this role."],
  ["გამორიცხული ქალაქის შესამოწმებლად წყაროს ინფორმაცია აკლია", "The source does not provide enough location information to check your exclusions."],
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
  ["სასურველი როლი:","Desired role:"],["თქვენი აღწერილი ინტერესი:","Your stated interest:"],["CV-ში ნახსენებია:","Mentioned in your CV:"],
  ["გამორიცხვის შესამოწმებლად წყაროს ინფორმაცია აკლია:","Source information is missing to check an exclusion:"],["გამორიცხული პირობა:","Excluded condition:"],
  ["მიმართულება:", "Field:"], ["ქალაქი:", "City:"], ["სამუშაო ფორმატი:", "Work format:"],
  ["განრიგი:", "Schedule:"], ["გამოცდილება:", "Experience:"], ["მინიმალური ანაზღაურება:", "Minimum salary:"],
  ["ენა:", "Language:"], ["უნარები:", "Skills:"], ["ემთხვევა თქვენს არჩევანს", "matches your preferences"],
  ["წყაროში უცნობია", "not stated in the source"], ["არ ემთხვევა აუცილებელ პირობას", "does not meet a required preference"],
];

export function responseError(status:number,data:{detail?:unknown;error?:unknown},locale:Locale){
  const detail=data.detail;
  if(typeof detail==="string"){
    const known=serviceMessages.find(pair=>pair.includes(detail));
    if(known)return known[locale==="en"?1:0];
  }
  const messages:Record<number,[string,string]>={
    401:["სესია დასრულდა. ხელახლა შედით ანგარიშში.","Your session ended. Sign in again."],
    403:["მოთხოვნა ვერ გადამოწმდა. განაახლეთ გვერდი და სცადეთ ხელახლა.","The request could not be verified. Reload and try again."],
    404:["მონაცემი აღარ არის ხელმისაწვდომი. განაახლეთ სია.","This item is unavailable. Refresh the list."],
    409:["მონაცემები შეიცვალა ან ჯერ არ არის მზად. შეამოწმეთ პროფილი და ანგარიშის სტატუსი.","Data changed or is not ready. Check your profile and account status."],
    413:["ფაილი ძალიან დიდია. აირჩიეთ უფრო მცირე ფაილი.","The file is too large. Choose a smaller file."],
    415:["ფაილის ფორმატი არ არის მხარდაჭერილი. გამოიყენეთ PDF ან DOCX.","This file format is not supported. Use PDF or DOCX."],
    422:["შეამოწმეთ შეყვანილი მონაცემები ან ფაილის ფორმატი და სცადეთ ხელახლა.","Check your entries or file format and try again."],
    429:["მოთხოვნების ლიმიტი ამოიწურა. სცადეთ მოგვიანებით.","Too many requests. Try again later."],
    503:["სერვისი დროებით მიუწვდომელია. სცადეთ მოგვიანებით.","The service is temporarily unavailable. Try again later."],
  };
  const pair=messages[status]||messages[503];return pair[locale==="en"?1:0];
}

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
