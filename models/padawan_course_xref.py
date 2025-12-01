from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import marshmallow as ma

from db import db

class PadawansCourses(db.Model):
    __tablename__ = "PadawansCourses"

    padawan_id = db.Column(UUID(as_uuid=True), db.ForeignKey("Padawans.padawan_id"), primary_key=True)
    course_id = db.Column(UUID(as_uuid=True), db.ForeignKey("Courses.course_id"), primary_key=True)

    enrollment_date = db.Column(db.Date(), default=datetime.today().date())
    completion_date = db.Column(db.Date())
    final_score = db.Column(db.Float())

    padawan = db.relationship("Padawans", back_populates="courses")
    course = db.relationship("Courses", back_populates="padawans")

    def __init__(self, padawan_id, course_id, enrollment_date=None, completion_date=None, final_score=None):
        self.padawan_id = padawan_id
        self.course_id = course_id
        self.enrollment_date = enrollment_date
        self.completion_date = completion_date
        self.final_score = final_score


    def new_padawan_course_obj():
        return PadawansCourses("", "", None, None, None)
    

class PadawansCoursesSchema(ma.Schema):
    class Meta:
        fields = ['enrollment_date', 'completion_date', 'final_score', 'padawan', 'course']

    enrollment_date = ma.fields.Date()
    completion_date = ma.fields.Date()
    final_score = ma.fields.Float()

    padawan = ma.fields.Nested("PadawansSchema", exclude=['courses'])
    course = ma.fields.Nested("CoursesSchema", exclude=['padawans'])


padawan_course_schema = PadawansCoursesSchema()
padawans_courses_schema = PadawansCoursesSchema(many=True)