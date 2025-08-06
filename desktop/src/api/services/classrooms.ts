import { Classroom } from "../types";

const API_BASE_URL = "http://localhost:8000";

export const classroomApi = {
  // Get all classrooms
  getClassrooms: async (): Promise<Classroom[]> => {
    const response = await fetch(`${API_BASE_URL}/classrooms/`);
    if (!response.ok) {
      throw new Error("Failed to fetch classrooms");
    }
    const backendClassrooms = await response.json();
    
    // Transform backend format to frontend format
    return backendClassrooms.map((classroom: any) => {
      const borderColors = ["blue", "green", "purple", "orange", "pink"] as const;
      return {
        id: classroom.id.toString(),
        name: classroom.name,
        grade: classroom.name, // Use name as grade for now
        borderColor: borderColors[parseInt(classroom.id) % borderColors.length],
        teacher: "Instructor", // Default teacher name
        subject: "Reading", // Default subject
        description: `A classroom for ${classroom.name}`,
      };
    });
  },

  // Get a single classroom by ID
  getClassroom: async (id: string): Promise<Classroom | null> => {
    try {
      const response = await fetch(`${API_BASE_URL}/classrooms/${id}`);
      if (!response.ok) {
        if (response.status === 404) {
          return null;
        }
        throw new Error("Failed to fetch classroom");
      }
      const classroom = await response.json();
      
      // Transform backend format to frontend format
      const borderColors = ["blue", "green", "purple", "orange", "pink"] as const;
      return {
        id: classroom.id.toString(),
        name: classroom.name,
        grade: classroom.name, // Use name as grade for now
        borderColor: borderColors[parseInt(classroom.id) % borderColors.length],
        teacher: "Instructor", // Default teacher name
        subject: "Reading", // Default subject
        description: `A classroom for ${classroom.name}`,
      };
    } catch (error) {
      console.error("Error fetching classroom:", error);
      return null;
    }
  },

  // Create a new classroom
  createClassroom: async (name: string): Promise<Classroom> => {
    const response = await fetch(`${API_BASE_URL}/classrooms/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ name }),
    });

    if (!response.ok) {
      throw new Error("Failed to create classroom");
    }

    const classroom = await response.json();
    
    // Transform backend format to frontend format
    const borderColors = ["blue", "green", "purple", "orange", "pink"] as const;
    return {
      id: classroom.id.toString(),
      name: classroom.name,
      grade: classroom.name, // Use name as grade for now
      borderColor: borderColors[parseInt(classroom.id) % borderColors.length],
      teacher: "Instructor", // Default teacher name
      subject: "Reading", // Default subject
      description: `A classroom for ${classroom.name}`,
    };
  },

  // Update classroom
  updateClassroom: async (
    id: string,
    updates: Partial<Classroom>,
  ): Promise<Classroom> => {
    const response = await fetch(`${API_BASE_URL}/classrooms/${id}`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ name: updates.name }),
    });

    if (!response.ok) {
      throw new Error("Failed to update classroom");
    }

    const classroom = await response.json();
    
    // Transform backend format to frontend format
    return {
      id: classroom.id.toString(),
      name: classroom.name,
      grade: updates.grade || classroom.name,
      borderColor: updates.borderColor || "blue",
      teacher: updates.teacher || "Instructor",
      subject: updates.subject || "Reading",
      description: updates.description || `A classroom for ${classroom.name}`,
    };
  },

  // Delete classroom
  deleteClassroom: async (id: string): Promise<void> => {
    const response = await fetch(`${API_BASE_URL}/classrooms/${id}`, {
      method: "DELETE",
    });

    if (!response.ok) {
      throw new Error("Failed to delete classroom");
    }
  },

};
