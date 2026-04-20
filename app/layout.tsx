import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'CSIRO Biomass Predictor',
  description: 'AI-powered pasture biomass estimation from images',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
