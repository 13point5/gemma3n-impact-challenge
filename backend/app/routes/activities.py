from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlmodel import Session, select
from typing import List, Dict, Any
from datetime import datetime
from ..database import get_session
from ..models import (
    Activity,
    ActivityCreate,
    ActivityRead,
    ActivityUpdate,
    Classroom,
)

router = APIRouter()


@router.post("/classrooms/{classroom_id}/activities/", response_model=ActivityRead)
def create_activity(
    classroom_id: int,
    activity: ActivityCreate,
    session: Session = Depends(get_session)
):
    """Create a new activity for a classroom"""
    # Check if classroom exists
    classroom = session.get(Classroom, classroom_id)
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")
    
    # Create activity
    db_activity = Activity.model_validate(activity, update={"classroom_id": classroom_id})
    session.add(db_activity)
    session.commit()
    session.refresh(db_activity)
    return db_activity


@router.get("/classrooms/{classroom_id}/activities/", response_model=List[ActivityRead])
def read_activities(classroom_id: int, session: Session = Depends(get_session)):
    """Get all activities for a classroom"""
    # Check if classroom exists
    classroom = session.get(Classroom, classroom_id)
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")
    
    activities = session.exec(
        select(Activity).where(Activity.classroom_id == classroom_id)
    ).all()
    return activities


@router.get("/classrooms/{classroom_id}/activities/{activity_id}", response_model=ActivityRead)
def read_activity(
    classroom_id: int, 
    activity_id: int, 
    session: Session = Depends(get_session)
):
    """Get a specific activity"""
    activity = session.get(Activity, activity_id)
    if not activity or activity.classroom_id != classroom_id:
        raise HTTPException(status_code=404, detail="Activity not found")
    return activity


@router.get("/classrooms/{classroom_id}/activities/{activity_id}/html", response_class=HTMLResponse)
def get_activity_html(
    classroom_id: int, 
    activity_id: int, 
    session: Session = Depends(get_session)
):
    """Get the activity HTML content"""
    activity = session.get(Activity, activity_id)
    if not activity or activity.classroom_id != classroom_id:
        raise HTTPException(status_code=404, detail="Activity not found")
    
    from fastapi import Response
    response = Response(
        content=activity.activity_html,
        media_type="text/html",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate"
        }
    )
    return response


@router.put("/classrooms/{classroom_id}/activities/{activity_id}", response_model=ActivityRead)
def update_activity(
    classroom_id: int,
    activity_id: int,
    activity_update: ActivityUpdate,
    session: Session = Depends(get_session)
):
    """Update an activity"""
    activity = session.get(Activity, activity_id)
    if not activity or activity.classroom_id != classroom_id:
        raise HTTPException(status_code=404, detail="Activity not found")
    
    update_data = activity_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(activity, field, value)
    
    # Update the updated_at timestamp
    activity.updated_at = datetime.now()
    
    session.add(activity)
    session.commit()
    session.refresh(activity)
    return activity


@router.delete("/classrooms/{classroom_id}/activities/{activity_id}")
def delete_activity(
    classroom_id: int,
    activity_id: int,
    session: Session = Depends(get_session)
):
    """Delete an activity"""
    activity = session.get(Activity, activity_id)
    if not activity or activity.classroom_id != classroom_id:
        raise HTTPException(status_code=404, detail="Activity not found")
    
    session.delete(activity)
    session.commit()
    return {"message": "Activity deleted successfully"}


@router.get("/classrooms/{classroom_id}/messages")
def get_classroom_messages(
    classroom_id: int,
    session: Session = Depends(get_session)
) -> List[Dict[str, Any]]:
    """Get messages for the first activity in a classroom"""
    # Check if classroom exists
    classroom = session.get(Classroom, classroom_id)
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")
    
    # Get the first activity for this classroom
    activities = session.exec(
        select(Activity)
        .where(Activity.classroom_id == classroom_id)
        .limit(1)
    ).all()
    
    if activities and activities[0].messages:
        return activities[0].messages
    
    return []


# Legacy endpoint for backwards compatibility with current frontend
@router.get("/activity/{classroom_id}")
async def get_activity_legacy(classroom_id: int, session: Session = Depends(get_session)):
    """Legacy endpoint - returns first activity for a classroom or default"""
    activities = session.exec(
        select(Activity).where(Activity.classroom_id == classroom_id).limit(1)
    ).all()
    
    if activities:
        return {
            "html": activities[0].activity_html,
            "updated_at": activities[0].updated_at.isoformat()
        }
    
    # Return default if no activities exist
    default_html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Welcome to the Learning Activity</title>
    <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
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
    
    return {
        "html": default_html,
        "updated_at": "2024-01-01T00:00:00Z"
    }


@router.get("/activity/{classroom_id}/html", response_class=HTMLResponse)
async def get_activity_html_legacy(classroom_id: int, session: Session = Depends(get_session)):
    """Legacy HTML endpoint"""
    result = await get_activity_legacy(classroom_id, session)
    
    from fastapi import Response
    response = Response(
        content=result["html"],
        media_type="text/html",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate"
        }
    )
    return response