import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { classroomApi } from "../services/classrooms";
import { Classroom } from "../types";

// Query keys for React Query caching
export const classroomKeys = {
  all: ["classrooms"] as const,
  lists: () => [...classroomKeys.all, "list"] as const,
  list: (filters: string) => [...classroomKeys.lists(), { filters }] as const,
  details: () => [...classroomKeys.all, "detail"] as const,
  detail: (id: string) => [...classroomKeys.details(), id] as const,
};

// Get all classrooms
export function useClassrooms() {
  return useQuery({
    queryKey: classroomKeys.lists(),
    queryFn: classroomApi.getClassrooms,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
}

// Get a single classroom
export function useClassroom(id: string) {
  return useQuery({
    queryKey: classroomKeys.detail(id),
    queryFn: () => classroomApi.getClassroom(id),
    enabled: !!id, // Only run query if id is provided
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
}


// Create classroom
export function useCreateClassroom() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (name: string) => classroomApi.createClassroom(name),
    onSuccess: () => {
      // Invalidate and refetch classroom list
      queryClient.invalidateQueries({ queryKey: classroomKeys.lists() });
    },
  });
}

// Update classroom
export function useUpdateClassroom() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      id,
      updates,
    }: {
      id: string;
      updates: Partial<Classroom>;
    }) => classroomApi.updateClassroom(id, updates),
    onSuccess: (updatedClassroom) => {
      // Update the cache with the new data
      queryClient.setQueryData(
        classroomKeys.detail(updatedClassroom.id),
        updatedClassroom,
      );
      // Invalidate the list to refetch
      queryClient.invalidateQueries({ queryKey: classroomKeys.lists() });
    },
  });
}

// Delete classroom
export function useDeleteClassroom() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: string) => classroomApi.deleteClassroom(id),
    onSuccess: () => {
      // Invalidate and refetch classroom list
      queryClient.invalidateQueries({ queryKey: classroomKeys.lists() });
    },
  });
}
