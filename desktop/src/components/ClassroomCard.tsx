import React from "react";
import { cn } from "@/utils/tailwind";
import { useNavigate } from "@tanstack/react-router";

interface ClassroomCardProps {
  id: string;
  grade: string;
  borderColor?: "blue" | "green" | "purple" | "orange" | "pink";
  onCreateTest?: () => void;
  onViewAnalytics?: () => void;
}

const borderColorVariants = {
  blue: "border-l-blue-500",
  green: "border-l-green-500",
  purple: "border-l-purple-500",
  orange: "border-l-orange-500",
  pink: "border-l-pink-500",
};

export default function ClassroomCard({
  id,
  grade,
  borderColor = "blue",
}: ClassroomCardProps) {
  const navigate = useNavigate();

  const handleCardClick = () => {
    navigate({
      to: "/classrooms/$id",
      params: { id: id },
    });
  };

  return (
    <div
      className={cn(
        "rounded-lg border border-gray-200 bg-white p-4 shadow-sm transition-all hover:shadow-md",
        "flex cursor-pointer flex-col border-l-4 hover:bg-gray-50",
        borderColorVariants[borderColor],
      )}
      onClick={handleCardClick}
    >
      <h3 className="text-lg font-bold text-gray-900 sm:text-xl">{grade}</h3>
    </div>
  );
}
