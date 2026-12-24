import type { Metadata } from "next";
import { Anuphan } from "next/font/google";
import "./globals.css";

const anuphan = Anuphan({ subsets: ["thai", "latin"], variable: "--font-anuphan" });

export const metadata: Metadata = {
  title: "Resume Analyzer",
  description: "วิเคราะห์ Resume เทียบกับตำแหน่ง AI & Data Solution Intern",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="th" className={anuphan.variable}>
      <body>{children}</body>
    </html>
  );
}
