import React, { useState } from "react";
import { 
  useActivities, 
  useCreateActivity, 
  useUpdateActivity, 
  useDeleteActivity,
  Activity,
  ActivityCreate,
  ActivityUpdate 
} from "../api/hooks/use-activities";
import { Button } from "./ui/button";
import { Input } from "./ui/input";
import { Label } from "./ui/label";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from "./ui/dialog";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./ui/card";
import { MoreVertical, Plus, FileText, Calendar, Edit, Trash2 } from "lucide-react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "./ui/dropdown-menu";
import { useNavigate } from "@tanstack/react-router";

interface ActivitiesTabProps {
  classroomId: string;
  classroomName: string;
}

export const ActivitiesTab = ({ classroomId, classroomName }: ActivitiesTabProps) => {
  const navigate = useNavigate();
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [isEditDialogOpen, setIsEditDialogOpen] = useState(false);
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false);
  const [selectedActivity, setSelectedActivity] = useState<Activity | null>(null);
  const [newActivityName, setNewActivityName] = useState("");
  const [editActivityName, setEditActivityName] = useState("");

  const { data: activities = [], isLoading, error } = useActivities(classroomId);
  const createMutation = useCreateActivity(classroomId);
  const updateMutation = useUpdateActivity(classroomId);
  const deleteMutation = useDeleteActivity(classroomId);

  const handleCreateActivity = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newActivityName.trim()) return;

    const defaultHtml = `<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>${newActivityName}</title>
    <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
</head>
<body class="bg-gray-50 font-sans min-h-screen">
    <div class="container mx-auto max-w-4xl p-6">
        <div class="bg-white rounded-xl shadow-md border border-gray-200 p-8 my-5">
            <h2 class="text-3xl font-bold text-gray-800 mb-4">${newActivityName}</h2>
            <p class="text-gray-600 leading-relaxed mb-6">
                This activity is ready to be customized. Use the AI chat to generate interactive content.
            </p>
            <div class="bg-blue-50 border-l-4 border-blue-400 p-5 rounded-r-lg">
                <p class="text-gray-700 mb-3">
                    <strong class="text-blue-800">Getting started:</strong> Ask the AI to create content for this activity.
                </p>
            </div>
        </div>
    </div>
</body>
</html>`;

    try {
      const activityData: ActivityCreate = {
        name: newActivityName.trim(),
        activity_html: defaultHtml,
        analytics_html: defaultHtml,
      };
      
      await createMutation.mutateAsync(activityData);
      setNewActivityName("");
      setIsCreateDialogOpen(false);
    } catch (error) {
      console.error("Failed to create activity:", error);
    }
  };

  const handleEditActivity = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedActivity || !editActivityName.trim()) return;

    try {
      const updateData: ActivityUpdate = {
        name: editActivityName.trim(),
      };
      
      await updateMutation.mutateAsync({
        activityId: selectedActivity.id,
        activity: updateData,
      });
      
      setIsEditDialogOpen(false);
      setSelectedActivity(null);
      setEditActivityName("");
    } catch (error) {
      console.error("Failed to update activity:", error);
    }
  };

  const handleDeleteActivity = async () => {
    if (!selectedActivity) return;

    try {
      await deleteMutation.mutateAsync(selectedActivity.id);
      setIsDeleteDialogOpen(false);
      setSelectedActivity(null);
    } catch (error) {
      console.error("Failed to delete activity:", error);
    }
  };

  const handleActivityClick = (activity: Activity) => {
    navigate({
      to: "/classrooms/$id/activity",
      params: { id: classroomId },
    });
  };

  const openEditDialog = (activity: Activity) => {
    setSelectedActivity(activity);
    setEditActivityName(activity.name);
    setIsEditDialogOpen(true);
  };

  const openDeleteDialog = (activity: Activity) => {
    setSelectedActivity(activity);
    setIsDeleteDialogOpen(true);
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <div className="h-8 w-32 rounded bg-gray-200 animate-pulse"></div>
            <div className="mt-1 h-4 w-48 rounded bg-gray-200 animate-pulse"></div>
          </div>
          <div className="h-10 w-32 rounded bg-gray-200 animate-pulse"></div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[...Array(3)].map((_, i) => (
            <div key={i} className="bg-white border rounded-lg p-4 animate-pulse">
              <div className="h-6 w-3/4 rounded bg-gray-200 mb-2"></div>
              <div className="h-4 w-1/2 rounded bg-gray-200 mb-4"></div>
              <div className="h-4 w-1/4 rounded bg-gray-200"></div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center py-12">
        <div className="text-red-600 mb-4">Failed to load activities</div>
        <Button variant="outline" onClick={() => window.location.reload()}>
          Try Again
        </Button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Activities</h1>
          <p className="text-gray-600">
            Manage learning activities for {classroomName}
          </p>
        </div>
        <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
          <DialogTrigger asChild>
            <Button className="mt-4 md:mt-0">
              <Plus className="h-4 w-4 mr-2" />
              Create Activity
            </Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Create New Activity</DialogTitle>
              <DialogDescription>
                Create a new learning activity. You can customize the content using AI chat after creation.
              </DialogDescription>
            </DialogHeader>
            <form onSubmit={handleCreateActivity}>
              <div className="space-y-4">
                <div>
                  <Label htmlFor="activity-name">Activity Name</Label>
                  <Input
                    id="activity-name"
                    value={newActivityName}
                    onChange={(e) => setNewActivityName(e.target.value)}
                    placeholder="Enter activity name..."
                    required
                  />
                </div>
              </div>
              <DialogFooter className="mt-6">
                <Button 
                  type="button" 
                  variant="outline" 
                  onClick={() => setIsCreateDialogOpen(false)}
                >
                  Cancel
                </Button>
                <Button 
                  type="submit" 
                  disabled={createMutation.isPending}
                >
                  {createMutation.isPending ? "Creating..." : "Create Activity"}
                </Button>
              </DialogFooter>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      {/* Activities Grid */}
      {activities.length === 0 ? (
        <div className="text-center py-12">
          <FileText className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-gray-900 mb-2">No activities yet</h3>
          <p className="text-gray-600 mb-6">
            Create your first learning activity to get started.
          </p>
          <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
            <DialogTrigger asChild>
              <Button>
                <Plus className="h-4 w-4 mr-2" />
                Create Activity
              </Button>
            </DialogTrigger>
          </Dialog>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {activities.map((activity) => (
            <Card 
              key={activity.id} 
              className="hover:shadow-md transition-all cursor-pointer group"
              onClick={() => handleActivityClick(activity)}
            >
              <CardHeader className="pb-3">
                <div className="flex items-start justify-between">
                  <div className="flex-1 min-w-0">
                    <CardTitle className="text-lg truncate">{activity.name}</CardTitle>
                    <CardDescription className="flex items-center gap-1 mt-1">
                      <Calendar className="h-3 w-3" />
                      {new Date(activity.created_at).toLocaleDateString()}
                    </CardDescription>
                  </div>
                  <DropdownMenu>
                    <DropdownMenuTrigger 
                      asChild
                      onClick={(e) => e.stopPropagation()}
                    >
                      <Button 
                        variant="ghost" 
                        size="icon" 
                        className="h-8 w-8 opacity-0 group-hover:opacity-100 transition-opacity"
                      >
                        <MoreVertical className="h-4 w-4" />
                      </Button>
                    </DropdownMenuTrigger>
                    <DropdownMenuContent align="end">
                      <DropdownMenuItem onClick={(e) => {
                        e.stopPropagation();
                        openEditDialog(activity);
                      }}>
                        <Edit className="h-4 w-4 mr-2" />
                        Edit
                      </DropdownMenuItem>
                      <DropdownMenuItem 
                        onClick={(e) => {
                          e.stopPropagation();
                          openDeleteDialog(activity);
                        }}
                        className="text-red-600"
                      >
                        <Trash2 className="h-4 w-4 mr-2" />
                        Delete
                      </DropdownMenuItem>
                    </DropdownMenuContent>
                  </DropdownMenu>
                </div>
              </CardHeader>
              <CardContent>
                <div className="flex items-center text-sm text-gray-500">
                  <FileText className="h-4 w-4 mr-1" />
                  Interactive Activity
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {/* Edit Dialog */}
      <Dialog open={isEditDialogOpen} onOpenChange={setIsEditDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Edit Activity</DialogTitle>
            <DialogDescription>
              Update the activity name and settings.
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={handleEditActivity}>
            <div className="space-y-4">
              <div>
                <Label htmlFor="edit-activity-name">Activity Name</Label>
                <Input
                  id="edit-activity-name"
                  value={editActivityName}
                  onChange={(e) => setEditActivityName(e.target.value)}
                  placeholder="Enter activity name..."
                  required
                />
              </div>
            </div>
            <DialogFooter className="mt-6">
              <Button 
                type="button" 
                variant="outline" 
                onClick={() => setIsEditDialogOpen(false)}
              >
                Cancel
              </Button>
              <Button 
                type="submit" 
                disabled={updateMutation.isPending}
              >
                {updateMutation.isPending ? "Saving..." : "Save Changes"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Delete Dialog */}
      <Dialog open={isDeleteDialogOpen} onOpenChange={setIsDeleteDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete Activity</DialogTitle>
            <DialogDescription>
              Are you sure you want to delete "{selectedActivity?.name}"? This action cannot be undone.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button 
              type="button" 
              variant="outline" 
              onClick={() => setIsDeleteDialogOpen(false)}
            >
              Cancel
            </Button>
            <Button 
              onClick={handleDeleteActivity}
              disabled={deleteMutation.isPending}
              variant="destructive"
            >
              {deleteMutation.isPending ? "Deleting..." : "Delete Activity"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
};