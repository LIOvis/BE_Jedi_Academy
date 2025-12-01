from sqlalchemy.dialects.postgresql import UUID
import marshmallow as ma
import uuid

from db import db

class Species(db.Model):
    __tablename__ = "Species"

    species_id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    species_name = db.Column(db.String(), unique=True, nullable=False)
    homeworld = db.Column(db.String())
    force_sensitive = db.Column(db.Boolean(), default=False)
    avg_lifespan = db.Column(db.Integer())

    padawans = db.relationship("Padawans", back_populates="species")

    def __init__(self, species_name, homeworld=None, force_sensitive=False, avg_lifespan=None):
        self.species_name = species_name
        self.homeworld = homeworld
        self.force_sensitive = force_sensitive
        self.avg_lifespan = avg_lifespan

    
    def new_species_obj():
        return Species("", None, False, None)
    

class SpeciesSchema(ma.Schema):
    class Meta:
        fields = ['species_id', 'species_name', 'homeworld', 'force_sensitive', 'avg_lifespan', 'padawans']

    species_id = ma.fields.UUID()
    species_name = ma.fields.String(required=True)
    homeworld = ma.fields.String()
    force_sensitive = ma.fields.Boolean(dump_default=False)
    avg_lifespan = ma.fields.Integer()

    padawans = ma.fields.Nested("PadawansSchema", many=True, exclude=['species'])


species_schema = SpeciesSchema()
many_species_schema = SpeciesSchema(many=True)