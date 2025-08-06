import React from "react";
import PageHeader from "../components/PageHeader";

interface PageLayoutProps {
  headerLeft?: React.ReactNode;
  headerRight?: React.ReactNode;
  children: React.ReactNode;
}

export default function PageLayout({
  headerLeft,
  headerRight,
  children,
}: PageLayoutProps) {
  return (
    <div className="flex h-full flex-col">
      {/* Sticky Header */}
      <PageHeader
        leftContent={headerLeft}
        rightContent={headerRight}
        className="sticky z-40"
      />

      {/* Scrollable Content */}
      <div className="flex-1 overflow-y-auto bg-gray-50 p-6">{children}</div>
    </div>
  );
}
