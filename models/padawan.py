from sqlalchemy.dialects.postgresql import UUID
import marshmallow as ma
import uuid

from db import db

class Padawans(db.Model):
    __tablename__ = "Padawans"

    padawan_id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    master_id = db.Column(UUID(as_uuid=True), db.ForeignKey("Masters.master_id", ondelete="SET NULL"))
    user_id = db.Column(UUID(as_uuid=True), db.ForeignKey("Users.user_id"))
    species_id = db.Column(UUID(as_uuid=True), db.ForeignKey("Species.species_id", ondelete="SET NULL"))
    padawan_name = db.Column(db.String(), unique=True, nullable=False)
    age = db.Column(db.Integer())
    training_level = db.Column(db.Integer())
    graduation_date = db.Column(db.DateTime())

    master = db.relationship("Masters", back_populates="padawans")
    user = db.relationship("Users", back_populates="padawan")
    species = db.relationship("Species", back_populates="padawans")
    courses = db.relationship("PadawansCourses", back_populates="padawan", cascade="all")

    def __init__(self, user_id, padawan_name, master_id=None, species_id=None, age=None, training_level=0, graduation_date=None):
        self.user_id = user_id
        self.padawan_name = padawan_name
        self.master_id = master_id
        self.species_id = species_id
        self.age = age
        self.training_level = training_level
        self.graduation_date = graduation_date

    
    def new_padawan_obj():
        return Padawans("", "", None, None, 0, None)


class PadawansSchema(ma.Schema):
    class Meta:
        fields = ['padawan_id', 'padawan_name', 'age', 'training_level', 'graduation_date', 'master', 'user', 'species', 'courses']

    padawan_id = ma.fields.UUID()
    padawan_name = ma.fields.String(required=True)
    age = ma.fields.Integer()
    training_level = ma.fields.Integer()
    graduation_date = ma.fields.DateTime()

    master = ma.fields.Nested("MastersSchema", exclude=['padawans', 'courses'])
    user = ma.fields.Nested("UsersSchema", exclude=['padawan', 'master'])
    species = ma.fields.Nested("SpeciesSchema", exclude=['padawans'])
    courses = ma.fields.Nested("PadawansCoursesSchema", many=True, exclude=['padawan'])


padawan_schema = PadawansSchema()
padawans_schema = PadawansSchema(many=True)