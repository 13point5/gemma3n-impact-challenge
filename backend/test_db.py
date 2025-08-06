#!/usr/bin/env python3
"""
Test script to verify database setup with Classroom and Student models
"""
from app.database import create_db_and_tables, get_session
from app.models import Classroom, Student
from sqlmodel import select


def test_database():
    """Test database connection and basic operations"""
    print("Creating database and tables...")
    create_db_and_tables()
    print("✅ Database and tables created successfully!")

    # Test creating a classroom and students
    print("\nTesting classroom and student creation...")
    session_gen = get_session()
    session = next(session_gen)

    try:
        # Create a test classroom
        test_classroom = Classroom(name="Math 101")
        session.add(test_classroom)
        session.commit()
        session.refresh(test_classroom)
        print(
            f"✅ Classroom created successfully! ID: {test_classroom.id}, "
            f"Name: {test_classroom.name}"
        )

        # Create test students
        student1 = Student(name="Alice", classroom_id=test_classroom.id)
        student2 = Student(name="Bob", classroom_id=test_classroom.id)
        student3 = Student(name="Charlie")  # No classroom assigned

        session.add(student1)
        session.add(student2)
        session.add(student3)
        session.commit()
        session.refresh(student1)
        session.refresh(student2)
        session.refresh(student3)

        print("✅ Students created successfully!")

        # Query classrooms and students back
        classrooms = session.exec(select(Classroom)).all()
        students = session.exec(select(Student)).all()

        print(f"✅ Found {len(classrooms)} classrooms in database:")
        for classroom in classrooms:
            print(f"   - ID: {classroom.id}, Name: {classroom.name}")

        print(f"✅ Found {len(students)} students in database:")
        for student in students:
            classroom_name = "Unassigned"
            if student.classroom_id:
                classroom_name = f"Classroom {student.classroom_id}"
            print(
                f"   - ID: {student.id}, Name: {student.name}, "
                f"Classroom: {classroom_name}"
            )

    except Exception as e:
        print(f"❌ Error during database operations: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    test_database()
