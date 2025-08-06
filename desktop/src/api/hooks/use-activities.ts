import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";

export interface Activity {
  id: number;
  name: string;
  classroom_id: number;
  activity_html: string;
  analytics_html: string;
  created_at: string;
  updated_at: string;
}

export interface ActivityCreate {
  name: string;
  activity_html: string;
  analytics_html: string;
}

export interface ActivityUpdate {
  name?: string;
  activity_html?: string;
  analytics_html?: string;
}

const fetchActivities = async (classroomId: string): Promise<Activity[]> => {
  const response = await fetch(`http://localhost:8000/classrooms/${classroomId}/activities/`);
  if (!response.ok) {
    throw new Error("Failed to fetch activities");
  }
  return response.json();
};

const createActivity = async (classroomId: string, activity: ActivityCreate): Promise<Activity> => {
  const response = await fetch(`http://localhost:8000/classrooms/${classroomId}/activities/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(activity),
  });
  if (!response.ok) {
    throw new Error("Failed to create activity");
  }
  return response.json();
};

const updateActivity = async (classroomId: string, activityId: number, activity: ActivityUpdate): Promise<Activity> => {
  const response = await fetch(`http://localhost:8000/classrooms/${classroomId}/activities/${activityId}`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(activity),
  });
  if (!response.ok) {
    throw new Error("Failed to update activity");
  }
  return response.json();
};

const deleteActivity = async (classroomId: string, activityId: number): Promise<void> => {
  const response = await fetch(`http://localhost:8000/classrooms/${classroomId}/activities/${activityId}`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    throw new Error("Failed to delete activity");
  }
};

export const useActivities = (classroomId: string) => {
  return useQuery({
    queryKey: ["activities", classroomId],
    queryFn: () => fetchActivities(classroomId),
    staleTime: 1000 * 60 * 5, // 5 minutes
  });
};

export const useCreateActivity = (classroomId: string) => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (activity: ActivityCreate) => createActivity(classroomId, activity),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["activities", classroomId] });
    },
  });
};

export const useUpdateActivity = (classroomId: string) => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ activityId, activity }: { activityId: number; activity: ActivityUpdate }) => 
      updateActivity(classroomId, activityId, activity),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["activities", classroomId] });
    },
  });
};

export const useDeleteActivity = (classroomId: string) => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (activityId: number) => deleteActivity(classroomId, activityId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["activities", classroomId] });
    },
  });
};