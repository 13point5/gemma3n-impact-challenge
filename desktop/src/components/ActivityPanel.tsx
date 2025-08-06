import React, {
  forwardRef,
  useImperativeHandle,
  useRef,
  useState,
  useEffect,
} from "react";
import { useActivities } from "../api/hooks/use-activities";
import { RefreshCw, FileText } from "lucide-react";

interface ActivityPanelProps {
  classId: string;
}

export interface ActivityPanelRef {
  refreshActivity: () => void;
}

export const ActivityPanel = forwardRef<ActivityPanelRef, ActivityPanelProps>(
  ({ classId }, ref) => {
    const {
      data: activities = [],
      isLoading,
      error,
      refetch,
    } = useActivities(classId);
    const iframeRef = useRef<HTMLIFrameElement>(null);
    const [refreshKey, setRefreshKey] = useState(0);
    const [htmlContent, setHtmlContent] = useState<string>("");
    const [fetchError, setFetchError] = useState<string | null>(null);

    // Get the first activity (or null if none exist)
    const firstActivity = activities.length > 0 ? activities[0] : null;

    // Fetch HTML content from backend when we have an activity
    useEffect(() => {
      const fetchHtmlContent = async () => {
        if (!firstActivity) {
          // No activities exist, show empty state content
          const emptyStateHtml = `<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>No Activity</title>
    <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
</head>
<body class="bg-gray-50 font-sans min-h-screen">
    <div class="container mx-auto max-w-4xl p-6">
        <div class="bg-white rounded-xl shadow-md border border-gray-200 p-8 my-5">
            <div class="text-center">
                <div class="text-6xl mb-4">📝</div>
                <h2 class="text-3xl font-bold text-gray-800 mb-4">No Activities Available</h2>
                <p class="text-gray-600 leading-relaxed mb-6">
                    There are no activities created for this classroom yet. 
                    Go back to the classroom page to create your first activity.
                </p>
                <div class="bg-blue-50 border-l-4 border-blue-400 p-5 rounded-r-lg">
                    <p class="text-gray-700 mb-3">
                        <strong class="text-blue-800">Getting started:</strong> Create an activity and then use AI chat to generate interactive content.
                    </p>
                </div>
            </div>
        </div>
    </div>
</body>
</html>`;
          setHtmlContent(emptyStateHtml);
          setFetchError(null);
          return;
        }

        try {
          setFetchError(null);
          const response = await fetch(
            `http://localhost:8000/classrooms/${classId}/activities/${firstActivity.id}/html?t=${refreshKey}`,
          );

          if (!response.ok) {
            throw new Error(`Failed to fetch activity: ${response.status}`);
          }

          const html = await response.text();
          setHtmlContent(html);
        } catch (error) {
          console.error("Failed to fetch HTML content:", error);
          setFetchError(
            error instanceof Error ? error.message : "Failed to load activity",
          );
        }
      };

      // Only fetch if we're not loading activities
      if (!isLoading) {
        fetchHtmlContent();
      }
    }, [classId, firstActivity?.id, refreshKey, isLoading]);

    const handleRefresh = () => {
      refetch();
      setRefreshKey((prev) => prev + 1);
    };

    // Expose refetch method via ref
    useImperativeHandle(
      ref,
      () => ({
        refreshActivity: handleRefresh,
      }),
      [refetch],
    );

    if (isLoading) {
      return (
        <div className="flex h-full items-center justify-center bg-gray-50">
          <div className="flex items-center gap-2 text-gray-600">
            <RefreshCw className="h-4 w-4 animate-spin" />
            Loading activity...
          </div>
        </div>
      );
    }

    if (error || fetchError) {
      return (
        <div className="flex h-full items-center justify-center bg-red-50">
          <div className="text-center">
            <div className="mb-2 text-red-600">
              Failed to load activity: {fetchError || error?.message}
            </div>
            <button
              onClick={handleRefresh}
              className="rounded bg-red-600 px-4 py-2 text-white hover:bg-red-700"
            >
              Retry
            </button>
          </div>
        </div>
      );
    }

    return (
      <div className="ml-2 flex h-full flex-col rounded-lg border bg-white shadow-sm">
        {/* Header */}
        <div className="flex items-center justify-between border-b px-4 py-3">
          <div className="flex items-center gap-2">
            <FileText className="h-4 w-4 text-gray-500" />
            <h2 className="font-medium text-gray-900">
              {firstActivity ? firstActivity.name : "Learning Activity"}
            </h2>
          </div>
          <button
            onClick={handleRefresh}
            className="rounded p-2 text-gray-500 hover:bg-gray-100 hover:text-gray-700"
            title="Refresh activity"
          >
            <RefreshCw className="h-4 w-4" />
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-hidden">
          {htmlContent ? (
            <iframe
              ref={iframeRef}
              srcDoc={htmlContent}
              className="h-full w-full border-0"
              style={{
                width: "100%",
                height: "100%",
              }}
              title="Learning Activity"
              sandbox="allow-scripts allow-same-origin allow-forms allow-modals"
            />
          ) : (
            <div className="flex h-full items-center justify-center bg-gray-50">
              <div className="flex items-center gap-2 text-gray-600">
                <RefreshCw className="h-4 w-4 animate-spin" />
                Loading activity content...
              </div>
            </div>
          )}
        </div>
      </div>
    );
  },
);

ActivityPanel.displayName = "ActivityPanel";
