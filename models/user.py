from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import marshmallow as ma
import uuid

from db import db

class Users(db.Model):
    __tablename__ = "Users"

    user_id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    temple_id = db.Column(UUID(as_uuid=True), db.ForeignKey("temples.temple_id"))
    username = db.Column(db.String(), unique=True, nullable=False)
    email = db.Column(db.String(), unique=True, nullable=False)
    password = db.Column(db.String(), nullable=False)
    force_rank = db.Column(db.String(), default='Youngling')
    midi_count = db.Column(db.Integer())
    is_active = db.Column(db.Boolean(), default=True)
    joined_date = db.Column(db.DateTime(), default=datetime.today())

    temple = db.relationship("Temples", back_populates="users")
    lightsabers = db.relationship("Lightsabers", back_populates="owner")
    padawan = db.relationship("Padawans", back_populates="user", uselist=False)
    master = db.relationship("Masters", back_populates="user", uselist=False)


    def __init__(self, username, email, password, temple_id=None, force_rank='Youngling', midi_count=0, is_active=True, joined_date=datetime.today()):
        self.username = username
        self.email = email
        self.password = password
        self.temple_id = temple_id
        self.force_rank = force_rank
        self.midi_count = midi_count
        self.is_active = is_active
        self.joined_date = joined_date

    
    def new_user_obj():
        return Users("", "", "", "", None, 'Youngling', 0, True, datetime.today())


class UsersSchema(ma.Schema):
    class Meta:
        fields = ['user_id', 'username', 'email', 'force_rank', 'midi_count', 'is_active', 'joined_date', 'temple', 'lightsabers', 'padawan', 'master']

    user_id = ma.fields.UUID()
    username = ma.fields.String(required=True)
    email = ma.fields.String(required=True)
    force_rank = ma.fields.String(required=True, dump_default='Youngling')
    midi_count = ma.fields.Integer()
    is_active = ma.fields.Boolean(dump_default=True)
    joined_date = ma.fields.DateTime(dump_default=datetime.today())

    temple = ma.fields.Nested("TemplesSchema", exclude=['users'])
    lightsabers = ma.fields.Nested("LightSabersSchema", many=True, exclude=['owner'])
    padawan = ma.fields.Nested("PadawanSchema", exclude=['user'])
    master = ma.fields.Nested("MastersSchema", exclude=['user'])


user_schema = UsersSchema()
users_schema = UsersSchema(many=True)