from sqlalchemy.dialects.postgresql import UUID
import marshmallow as ma
import uuid

from db import db

class Masters(db.Model):
    __tablename__ = "Masters"

    master_id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = db.Column(UUID(as_uuid=True), db.ForeignKey("Users.user_id", ondelete="CASCADE"))
    master_name = db.Column(db.String(), unique=True, nullable=False)
    specialization = db.Column(db.String())
    years_training = db.Column(db.Integer())
    max_padawans = db.Column(db.Integer())

    user = db.relationship("Users", back_populates="master")
    padawans = db.relationship("Padawans", back_populates="master")
    courses = db.relationship("Courses", back_populates="instructor")

    def __init__(self, user_id, master_name, specialization=None, years_training=0, max_padawans=0):
        self.user_id = user_id
        self.master_name = master_name
        self.specialization = specialization
        self.years_training = years_training
        self.max_padawans = max_padawans


    def new_master_obj():
        return Masters("", "", None, 0, 0)
    

class MastersSchema(ma.Schema):
    class Meta:
        fields = ['master_id', 'master_name', 'specialization', 'years_training', 'max_padawans', 'user', 'padawans', 'courses']

    master_id = ma.fields.UUID()
    master_name = ma.fields.String(required=True)
    specialization = ma.fields.String()
    years_training = ma.fields.Integer()
    max_padawans = ma.fields.Integer()

    user = ma.fields.Nested('UsersSchema', exclude=['master', 'padawan'])
    padawans = ma.fields.Nested('PadawansSchema', many=True, exclude=['master'])
    courses = ma.fields.Nested('CoursesSchema', many=True, exclude=['instructor'])


master_schema = MastersSchema()
masters_schema = MastersSchema(many=True)