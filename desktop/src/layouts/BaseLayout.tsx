import React from "react";

export default function BaseLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="h-screen bg-white">
      <main className="h-full w-full">{children}</main>
    </div>
  );
}
