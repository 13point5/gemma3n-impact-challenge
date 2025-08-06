import React from "react";

interface PageHeaderProps {
  leftContent?: React.ReactNode;
  rightContent?: React.ReactNode;
  className?: string;
}

export default function PageHeader({
  leftContent,
  rightContent,
  className = "",
}: PageHeaderProps) {
  return (
    <div
      className={`flex items-center justify-between border-b border-gray-200 bg-white px-6 py-4 ${className}`}
    >
      <div>{leftContent}</div>
      <div>{rightContent}</div>
    </div>
  );
}
