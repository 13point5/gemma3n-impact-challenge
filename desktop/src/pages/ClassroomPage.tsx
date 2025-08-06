import React from "react";
import { useParams } from "@tanstack/react-router";
import PageLayout from "../layouts/PageLayout";
import PageBreadcrumb from "../components/PageBreadcrumb";
import { Button } from "../components/ui/button";
import { useNavigate } from "@tanstack/react-router";
import { useClassroom } from "../api";
import { ActivitiesTab } from "../components/ActivitiesTab";

export default function ClassroomPage() {
  const { id } = useParams({ from: "/classrooms/$id" });
  const navigate = useNavigate();
  const { data: classroom, isLoading, error } = useClassroom(id);

  if (isLoading) {
    return (
      <PageLayout>
        <div className="space-y-6">
          {/* Loading skeleton */}
          <div className="animate-pulse">
            <div className="mb-6 h-8 w-64 rounded bg-gray-200"></div>
            <div className="rounded-lg border border-gray-200 bg-white p-6 shadow-sm">
              <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
                <div className="flex items-center gap-3">
                  <div className="h-8 w-8 rounded bg-gray-200"></div>
                  <div>
                    <div className="mb-1 h-8 w-12 rounded bg-gray-200"></div>
                    <div className="h-4 w-16 rounded bg-gray-200"></div>
                  </div>
                </div>
                <div>
                  <div className="mb-1 h-4 w-12 rounded bg-gray-200"></div>
                  <div className="h-6 w-20 rounded bg-gray-200"></div>
                </div>
                <div>
                  <div className="mb-1 h-4 w-12 rounded bg-gray-200"></div>
                  <div className="h-6 w-24 rounded bg-gray-200"></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </PageLayout>
    );
  }

  if (error || !classroom) {
    return (
      <PageLayout>
        <div className="text-center">
          <h1 className="text-2xl font-bold text-gray-900">
            Classroom Not Found
          </h1>
          <p className="mt-2 text-gray-600">
            The classroom you&apos;re looking for doesn&apos;t exist.
          </p>
          <Button onClick={() => navigate({ to: "/" })} className="mt-4">
            Back to Classrooms
          </Button>
        </div>
      </PageLayout>
    );
  }

  const breadcrumbItems = [
    {
      label: "Classrooms",
      href: "/",
    },
    {
      label: classroom.name,
      isCurrentPage: true,
    },
  ];

  const headerLeft = <PageBreadcrumb items={breadcrumbItems} />;

  return (
    <PageLayout headerLeft={headerLeft}>
      <ActivitiesTab classroomId={id} classroomName={classroom.name} />
    </PageLayout>
  );
}
