import ollama
from fastapi.responses import HTMLResponse
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict

# Fixed nonce for CSP - simpler than dynamic nonces for our use case
FIXED_NONCE = "classlm-activity-nonce-2024"

router = APIRouter()

# In-memory storage for activity HTML content
# Format: {class_id: html_content}
activity_storage: Dict[str, str] = {}


class ActivityResponse(BaseModel):
    html: str
    updated_at: str


class ToolExecutionRequest(BaseModel):
    tool_name: str
    params: Dict[str, str]
    class_id: str


@router.get("/activity/{class_id}")
async def get_activity(class_id: str):
    """Get the current activity HTML for a classroom as JSON"""
    if class_id not in activity_storage:
        # Return a default activity if none exists
        default_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';">
            <title>Welcome to the Learning Activity</title>
            <style>
                body { 
                    font-family: Arial, sans-serif; 
                    padding: 20px; 
                    max-width: 800px; 
                    margin: 0 auto; 
                    background-color: #f8f9fa;
                }
                .welcome-card {
                    background: white;
                    border: 1px solid #e9ecef;
                    border-radius: 12px;
                    padding: 32px;
                    margin: 20px 0;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }
                .activity-title {
                    color: #333;
                    margin-bottom: 16px;
                    font-size: 24px;
                }
                .activity-description {
                    color: #666;
                    line-height: 1.6;
                    margin-bottom: 16px;
                }
                .getting-started {
                    background: #e3f2fd;
                    padding: 20px;
                    border-radius: 8px;
                    border-left: 4px solid #2196f3;
                }
                .example-prompt {
                    background: #f5f5f5;
                    padding: 12px;
                    border-radius: 6px;
                    font-family: monospace;
                    color: #333;
                    margin-top: 8px;
                }
            </style>
        </head>
        <body>
            <div class="welcome-card">
                <h2 class="activity-title">🎓 Welcome to Your Learning Activity!</h2>
                <p class="activity-description">
                    This is where your generated learning activities will appear. 
                    Start chatting with the AI tutor to create interactive quizzes, 
                    exercises, and educational content tailored to your needs.
                </p>
                <div class="getting-started">
                    <p class="activity-description">
                        <strong>Getting started:</strong> Try asking for something like:
                    </p>
                    <div class="example-prompt">
                        "Create a math quiz for 8th grade algebra"
                    </div>
                    <p class="activity-description" style="margin-top: 12px;">
                        Watch as your personalized learning content appears here!
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
        activity_storage[class_id] = default_html

    return ActivityResponse(
        html=activity_storage[class_id],
        updated_at="2024-01-01T00:00:00Z",  # Placeholder timestamp
    )


@router.get("/activity/{class_id}/html", response_class=HTMLResponse)
async def get_activity_html(class_id: str):
    """Serve the current activity HTML directly with proper headers and fixed nonce CSP"""

    if (
        class_id not in activity_storage
        or "tailwindcss" not in activity_storage.get(class_id, "")
    ):
        # Return a default activity if none exists (regenerate if old version without Tailwind)
        default_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Welcome to the Learning Activity</title>
    <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
    <style nonce="{FIXED_NONCE}">
        /* Custom styles only if needed - most styling done with Tailwind */
    </style>
</head>
<body class="bg-gray-50 font-sans min-h-screen">
    <div class="container mx-auto max-w-4xl p-6">
        <div class="bg-white rounded-xl shadow-md border border-gray-200 p-8 my-5">
            <h2 class="text-3xl font-bold text-gray-800 mb-4 flex items-center gap-2">
                🎓 Welcome to Your Learning Activity!
            </h2>
            <p class="text-gray-600 leading-relaxed mb-6">
                This is where your generated learning activities will appear. 
                Start chatting with the AI tutor to create interactive quizzes, 
                exercises, and educational content tailored to your needs.
            </p>
            <div class="bg-blue-50 border-l-4 border-blue-400 p-5 rounded-r-lg">
                <p class="text-gray-700 mb-3">
                    <strong class="text-blue-800">Getting started:</strong> Try asking for something like:
                </p>
                <div class="bg-gray-100 p-3 rounded-md font-mono text-sm text-gray-800 border">
                    "Create a math quiz for 8th grade algebra"
                </div>
                <p class="text-gray-700 mt-3">
                    Watch as your personalized learning content appears here!
                </p>
            </div>
        </div>
    </div>
</body>
</html>"""
        activity_storage[class_id] = default_html

    # Return HTML with fixed nonce-based CSP
    from fastapi import Response

    response = Response(
        content=activity_storage[class_id],
        media_type="text/html",
        headers={
            "Content-Security-Policy": f"default-src 'self'; script-src * 'nonce-{FIXED_NONCE}'; style-src * 'nonce-{FIXED_NONCE}'; img-src * data: blob:; font-src * data:; connect-src *;",
            "Cache-Control": "no-cache, no-store, must-revalidate",
        },
    )

    return response


@router.put("/activity/{class_id}")
async def update_activity(class_id: str, html_content: str):
    """Update the activity HTML for a classroom (used by tool execution)"""
    activity_storage[class_id] = html_content
    return {
        "success": True,
        "message": f"Activity updated for class {class_id}",
    }


@router.post("/execute-tool")
async def execute_tool(request: ToolExecutionRequest):
    """Execute a tool command and update the activity"""
    try:
        if request.tool_name == "edit_file":
            # Validate required parameters
            if (
                "name" not in request.params
                or "old_str" not in request.params
                or "new_str" not in request.params
            ):
                raise HTTPException(
                    status_code=400,
                    detail="edit_file requires name, old_str, and new_str parameters",
                )

            name = request.params["name"]
            old_str = request.params["old_str"]
            new_str = request.params["new_str"]

            # Validate parameters
            if name != "activity.html":
                raise HTTPException(
                    status_code=400,
                    detail="Only activity.html file can be edited",
                )

            if old_str == new_str:
                raise HTTPException(
                    status_code=400,
                    detail="old_str and new_str must be different",
                )

            if not old_str.strip():
                raise HTTPException(
                    status_code=400, detail="old_str cannot be empty"
                )

            # Get current activity content
            if request.class_id not in activity_storage:
                raise HTTPException(
                    status_code=404,
                    detail=f"No activity found for class {request.class_id}",
                )

            current_content = activity_storage[request.class_id]

            # Check if old_str exists and is unique
            occurrences = current_content.count(old_str)
            if occurrences == 0:
                raise HTTPException(
                    status_code=400, detail="old_str not found in activity.html"
                )

            if occurrences > 1:
                raise HTTPException(
                    status_code=400,
                    detail=f"old_str appears {occurrences} times in activity.html. It must be unique.",
                )

            # Perform the replacement
            new_content = current_content.replace(old_str, new_str)

            # Update the activity storage
            activity_storage[request.class_id] = new_content

            return {
                "success": True,
                "message": f"Successfully updated activity.html for class {request.class_id}",
                "tool_name": request.tool_name,
                "file": name,
            }

        else:
            raise HTTPException(
                status_code=400, detail=f"Unknown tool: {request.tool_name}"
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Tool execution failed: {str(e)}"
        )


# Keep the old endpoint for backwards compatibility
@router.get("/activity", response_class=HTMLResponse)
def get_activity_legacy():
    """Legacy endpoint - redirects to default classroom"""
    return activity_storage.get("default", "<h1>No activity found</h1>")
