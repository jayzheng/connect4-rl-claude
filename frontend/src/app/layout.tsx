import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import Link from "next/link";
import "./globals.css";

const geistSans = Geist({ variable: "--font-geist-sans", subsets: ["latin"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Connect 4 AI",
  description: "Play Connect 4 against a deep reinforcement learning AI",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body className={`${geistSans.variable} ${geistMono.variable} antialiased bg-gray-900 min-h-screen`}>
        <nav className="bg-gray-800 border-b border-gray-700">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex h-14 items-center justify-between">
              <Link href="/" className="text-xl font-bold text-white hover:text-blue-400 transition-colors">
                Connect 4 AI
              </Link>
              <div className="flex gap-6">
                <Link href="/play" className="text-gray-300 hover:text-white transition-colors">
                  Play
                </Link>
                <Link href="/replay" className="text-gray-300 hover:text-white transition-colors">
                  Replay
                </Link>
                <Link href="/training" className="text-gray-300 hover:text-white transition-colors">
                  Training
                </Link>
                <Link href="/visualization" className="text-gray-300 hover:text-white transition-colors">
                  Visualization
                </Link>
              </div>
            </div>
          </div>
        </nav>
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {children}
        </main>
      </body>
    </html>
  );
}
