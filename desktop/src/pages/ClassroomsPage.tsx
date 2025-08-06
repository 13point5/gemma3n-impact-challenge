import React, { useState } from "react";
import { useNavigate } from "@tanstack/react-router";
import PageLayout from "../layouts/PageLayout";
import ClassroomCard from "../components/ClassroomCard";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from "../components/ui/dialog";
import { Plus } from "lucide-react";
import { useClassrooms, useCreateClassroom } from "../api";

export default function ClassroomsPage() {
  const navigate = useNavigate();
  const { data: classrooms = [], isLoading, error } = useClassrooms();
  const createClassroomMutation = useCreateClassroom();
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [className, setClassName] = useState("");

  const handleCreateTest = (classroomId: string) => {
    console.log(`Creating test for classroom ${classroomId}`);
    navigate({ to: "/classrooms/$id/create-test", params: { id: classroomId } });
  };

  const handleViewAnalytics = (classroomId: string) => {
    console.log(`Viewing analytics for classroom ${classroomId}`);
    // TODO: Navigate to analytics page
  };

  const handleCreateClassroom = async () => {
    if (className.trim()) {
      try {
        await createClassroomMutation.mutateAsync(className.trim());
        setClassName("");
        setIsDialogOpen(false);
      } catch (error) {
        console.error("Failed to create classroom:", error);
        // TODO: Show error toast/notification
      }
    }
  };

  const headerLeft = (
    <div>
      <h1 className="text-2xl font-bold text-gray-900">
        My Classrooms
      </h1>
    </div>
  );

  const headerRight = (
    <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
      <DialogTrigger asChild>
        <Button className="flex items-center gap-2">
          <Plus className="h-4 w-4" />
          Create Classroom
        </Button>
      </DialogTrigger>
      <DialogContent className="sm:max-w-[425px]">
        <DialogHeader>
          <DialogTitle>Create New Classroom</DialogTitle>
          <DialogDescription>
            Enter a name for your new classroom.
          </DialogDescription>
        </DialogHeader>
        <div className="grid gap-4 py-4">
          <div className="grid grid-cols-4 items-center gap-4">
            <Label htmlFor="className" className="text-right">
              Name
            </Label>
            <Input
              id="className"
              value={className}
              onChange={(e) => setClassName(e.target.value)}
              placeholder="e.g., Grade 5A"
              className="col-span-3"
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  handleCreateClassroom();
                }
              }}
            />
          </div>
        </div>
        <DialogFooter>
          <Button
            type="submit"
            onClick={handleCreateClassroom}
            disabled={!className.trim() || createClassroomMutation.isPending}
          >
            {createClassroomMutation.isPending ? "Creating..." : "Create Classroom"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );

  if (error) {
    return (
      <PageLayout headerLeft={headerLeft} headerRight={headerRight}>
        <div className="rounded-lg border border-red-200 bg-red-50 p-6">
          <h2 className="mb-2 text-lg font-semibold text-red-800">
            Error Loading Classrooms
          </h2>
          <p className="text-red-600">
            There was an error loading your classrooms. Please try again later.
          </p>
        </div>
      </PageLayout>
    );
  }

  return (
    <PageLayout headerLeft={headerLeft} headerRight={headerRight}>
      <h2 className="mb-6 text-xl font-semibold text-gray-900">Select a classroom to get started</h2>

      {isLoading ? (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 md:gap-6 lg:grid-cols-3 xl:grid-cols-4 2xl:grid-cols-5">
          {/* Loading skeleton */}
          {Array.from({ length: 5 }).map((_, index) => (
            <div
              key={index}
              className="min-h-[140px] animate-pulse rounded-lg border border-gray-200 bg-white p-4 shadow-sm sm:p-6"
            >
              <div className="mb-4 flex-1">
                <div className="mb-2 h-6 rounded bg-gray-200"></div>
                <div className="h-4 w-20 rounded bg-gray-200"></div>
              </div>
              <div className="flex flex-col gap-2 sm:flex-row sm:gap-3">
                <div className="h-8 flex-1 rounded bg-gray-200"></div>
                <div className="h-8 flex-1 rounded bg-gray-200"></div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 md:gap-6 lg:grid-cols-3 xl:grid-cols-4 2xl:grid-cols-5">
          {classrooms.map((classroom) => (
            <ClassroomCard
              key={classroom.id}
              id={classroom.id}
              grade={classroom.name}
              borderColor={classroom.borderColor}
              onCreateTest={() => handleCreateTest(classroom.id)}
              onViewAnalytics={() => handleViewAnalytics(classroom.id)}
            />
          ))}
        </div>
      )}
    </PageLayout>
  );
}
