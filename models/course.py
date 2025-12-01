from sqlalchemy.dialects.postgresql import UUID
import marshmallow as ma
import uuid

from db import db

class Courses(db.Model):
    __tablename__ = "Courses"

    course_id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    instructor_id = db.Column(UUID(as_uuid=True), db.ForeignKey("Masters.master_id", ondelete="SET NULL"))
    course_name = db.Column(db.String(), unique=True, nullable=False)
    difficulty = db.Column(db.String(), default='Low')
    duration_weeks = db.Column(db.Integer(), default=15)
    max_students = db.Column(db.Integer(), default=20)

    instructor = db.relationship("Masters", back_populates="courses")
    padawans = db.relationship("PadawansCourses", back_populates="course", cascade="all")

    def __init__(self, course_name, instructor_id=None, difficulty='Low', duration_weeks=15, max_students=20):
        self.course_name = course_name
        self.instructor_id = instructor_id
        self.difficulty = difficulty
        self.duration_weeks = duration_weeks
        self.max_students = max_students


    def new_course_obj():
        return Courses("", None, 'Low', 15, 20)


class CoursesSchema(ma.Schema):
    class Meta:
        fields = ['course_id', 'course_name', 'difficulty', 'duration_weeks', 'max_students', 'instructor', 'padawans']

    course_id = ma.fields.UUID()
    course_name = ma.fields.String(required=True)
    difficulty = ma.fields.String(dump_default='Low')
    duration_weeks = ma.fields.Integer(dump_default=15)
    max_students = ma.fields.Integer(dump_default=20)
    
    instructor = ma.fields.Nested("MastersSchema", exclude=['user', 'courses'])
    padawans = ma.fields.Nested("PadawansCoursesSchema", many=True, exclude=['course'])


course_schema = CoursesSchema()
courses_schema = CoursesSchema(many=True)