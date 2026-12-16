import type { Metadata } from "next";
import localFont from "next/font/local";
import { cookies } from "next/headers";
import { LocaleProvider, SkipLink } from "@/lib/locale";
import { validLocale } from "@/lib/translations";
import "./globals.css";

const georgian = localFont({ src: "./fonts/NotoSansGeorgian.ttf", variable: "--font-georgian", display: "swap", weight: "100 900" });

export const metadata: Metadata = {
  title: "CareerCards",
  description: "სამსახური, სტაჟირება და სწავლის შესაძლებლობები ქართველი სტუდენტებისთვის.",
};

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  const locale = validLocale((await cookies()).get("cc_locale")?.value);
  return (
    <html lang={locale} className={georgian.variable}>
      <body><LocaleProvider initialLocale={locale}><SkipLink/>{children}</LocaleProvider></body>
    </html>
  );
}
