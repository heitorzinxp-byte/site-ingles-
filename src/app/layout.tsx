import type { Metadata } from "next";
import { Atkinson_Hyperlegible, Bungee, Lilita_One, Nunito } from "next/font/google";
import "./globals.css";

const lilita = Lilita_One({ weight: "400", subsets: ["latin"], variable: "--font-lilita" });
const nunito = Nunito({ weight: ["600", "800"], subsets: ["latin"], variable: "--font-nunito" });
const bungee = Bungee({ weight: "400", subsets: ["latin"], variable: "--font-bungee" });
const atkinson = Atkinson_Hyperlegible({ weight: ["400", "700"], subsets: ["latin"], variable: "--font-atkinson" });

export const metadata: Metadata = {
  title: "Bora, bicho!",
  description: "Seu inglês de todo dia.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-BR" className={`${lilita.variable} ${nunito.variable} ${bungee.variable} ${atkinson.variable}`}>
      <body>{children}</body>
    </html>
  );
}
