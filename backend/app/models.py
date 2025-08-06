from sqlmodel import SQLModel, Field, Relationship, Text, JSON
from typing import Optional, List, Dict, Any
from datetime import datetime


class ClassroomBase(SQLModel):
    name: str


class Classroom(ClassroomBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: Optional[datetime] = Field(default_factory=datetime.now)
    
    # Relationship to activities
    activities: List["Activity"] = Relationship(back_populates="classroom")


class ClassroomCreate(ClassroomBase):
    pass


class ClassroomRead(ClassroomBase):
    id: int
    created_at: datetime


class ClassroomUpdate(SQLModel):
    name: Optional[str] = None


class ActivityBase(SQLModel):
    name: str
    activity_html: str = Field(sa_type=Text)
    analytics_html: str = Field(sa_type=Text)
    messages: Optional[List[Dict[str, Any]]] = Field(default_factory=list, sa_type=JSON)


class Activity(ActivityBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    classroom_id: int = Field(foreign_key="classroom.id")
    created_at: Optional[datetime] = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = Field(default_factory=datetime.now)
    
    # Relationship back to classroom
    classroom: Optional[Classroom] = Relationship(back_populates="activities")


class ActivityCreate(ActivityBase):
    pass


class ActivityRead(ActivityBase):
    id: int
    classroom_id: int
    created_at: datetime
    updated_at: datetime


class ActivityUpdate(SQLModel):
    name: Optional[str] = None
    activity_html: Optional[str] = Field(default=None, sa_type=Text)
    analytics_html: Optional[str] = Field(default=None, sa_type=Text)
    messages: Optional[List[Dict[str, Any]]] = Field(default=None, sa_type=JSON)