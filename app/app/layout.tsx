import type { Metadata } from "next";
import localFont from "next/font/local";
import "./globals.css";

const georgian = localFont({ src: "./fonts/NotoSansGeorgian.ttf", variable: "--font-georgian", display: "swap", weight: "100 900" });

export const metadata: Metadata = {
  title: "CareerCards",
  description: "სამსახური, სტაჟირება და სწავლის შესაძლებლობები ქართველი სტუდენტებისთვის.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ka" className={georgian.variable}>
      <body><a className="skip-link" href="#content">შინაარსზე გადასვლა</a>{children}</body>
    </html>
  );
}
