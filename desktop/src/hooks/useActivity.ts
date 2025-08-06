import { useQuery } from "@tanstack/react-query";

interface ActivityResponse {
  html: string;
  updated_at: string;
}

const fetchActivity = async (classId: string): Promise<ActivityResponse> => {
  const response = await fetch(`http://localhost:8000/activity/${classId}`);
  if (!response.ok) {
    throw new Error("Failed to fetch activity");
  }
  return response.json();
};

export const useActivity = (classId: string) => {
  return useQuery({
    queryKey: ["activity", classId],
    queryFn: () => fetchActivity(classId),
    staleTime: 1000 * 60 * 5, // Consider data fresh for 5 minutes
    refetchInterval: 1000 * 30, // Refetch every 30 seconds to check for updates
  });
};