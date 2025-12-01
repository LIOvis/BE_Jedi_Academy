from sqlalchemy.dialects.postgresql import UUID
import marshmallow as ma
import uuid

from db import db

class Lightsabers(db.Model):
    __tablename__ = "Lightsabers"

    saber_id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_id = db.Column(UUID(as_uuid=True), db.ForeignKey("Users.user_id", ondelete="SET NULL"))
    crystal_id = db.Column(UUID(as_uuid=True), db.ForeignKey("Crystals.crystal_id", ondelete="SET NULL"))
    saber_name = db.Column(db.String(), unique=True, nullable=False)
    hilt_material = db.Column(db.String())
    blade_color = db.Column(db.String())
    is_completed = db.Column(db.Boolean(), default=False)

    owner = db.relationship("Users", back_populates="lightsabers")
    crystal = db.relationship("Crystals", back_populates="lightsabers")

    def __init__(self, owner_id, saber_name, crystal_id=None, hilt_material=None, blade_color=None, is_completed=False):
        self.owner_id = owner_id
        self.saber_name = saber_name
        self.crystal_id = crystal_id
        self.hilt_material = hilt_material
        self.blade_color = blade_color
        self.is_completed = is_completed

    
    def new_lightsaber_obj():
        return Lightsabers("", "", None, None, None, False)
    

class LightsabersSchema(ma.Schema):
    class Meta:
        fields = ['saber_id', 'saber_name', 'hilt_material', 'blade_color', 'is_completed', 'owner', 'crystal']

    saber_id = ma.fields.UUID()
    saber_name = ma.fields.String(required=True)
    hilt_material = ma.fields.String()
    blade_color = ma.fields.String()
    is_completed = ma.fields.Boolean(dump_default=False)

    owner = ma.fields.Nested("UsersSchema", exclude=['lightsabers'])
    crystal = ma.fields.Nested("CrystalsSchema", exclude=['lightsabers'])


lightsaber_schema = LightsabersSchema()
lightsabers_schema = LightsabersSchema(many=True)