from sqlalchemy.dialects.postgresql import UUID
import marshmallow as ma
import uuid

from db import db

class Courses(db.Model):
    __tablename__ = "Courses"

    course_id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    instructor_id = db.Column(UUID(as_uuid=True), db.ForeignKey("Masters.master_id", ondelete="SET NULL"))
    course_name = db.Column(db.String(), unique=True, nullable=False)
    difficulty = db.Column(db.String())
    duration_weeks = db.Column(db.Integer())
    max_students = db.Column(db.Integer())

    instructor = db.relationship("Masters", back_populates="courses")
    padawans = db.relationship("PadawansCourses", back_populates="course", cascade="all")

    def __init__(self, course_name, instructor_id=None, difficulty=None, duration_weeks=None, max_students=None):
        self.course_name = course_name
        self.instructor_id = instructor_id
        self.difficulty = difficulty
        self.duration_weeks = duration_weeks
        self.max_students = max_students


    def new_course_obj():
        Courses("", None, None, None, None)


class CoursesSchema(ma.Schema):
    class Meta:
        fields = ['course_id', 'course_name', 'instructor_id', 'difficulty', 'duration_weeks', 'max_students', 'instructor', 'padawans']

    course_id = ma.fields.UUID()
    course_name = ma.fields.String(required=True)
    difficulty = ma.fields.String()
    durration_weeks = ma.fields.Integer()
    max_students = ma.fields.Integer()
    
    instructor = ma.fields.Nested("MastersSchema", exclude=['user', 'padawans', 'courses'])
    padawans = ma.fields.Nested("PadawansSchema", many=True, exclude=['master', 'user', 'courses'])


course_schema = CoursesSchema()
courses_schema = CoursesSchema(many=True)