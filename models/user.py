from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import marshmallow as ma
import uuid

from db import db

class Users(db.Model):
    __tablename__ = "Users"

    user_id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    temple_id = db.Column(UUID(as_uuid=True), db.ForeignKey("Temples.temple_id"))
    username = db.Column(db.String(), unique=True, nullable=False)
    email = db.Column(db.String(), unique=True, nullable=False)
    password = db.Column(db.String(), nullable=False)
    force_rank = db.Column(db.String(), default='Youngling')
    midi_count = db.Column(db.Integer())
    is_active = db.Column(db.Boolean(), default=True)
    joined_date = db.Column(db.Date(), default=datetime.today().date())

    temple = db.relationship("Temples", back_populates="users")
    lightsabers = db.relationship("Lightsabers", back_populates="owner")
    padawan = db.relationship("Padawans", back_populates="user", uselist=False)
    master = db.relationship("Masters", back_populates="user", uselist=False)
    auth = db.relationship("AuthTokens", back_populates="user", uselist=False, cascade="all")


    def __init__(self, username, email, password, temple_id=None, force_rank='Youngling', midi_count=0, is_active=True, joined_date=datetime.today().date()):
        self.username = username
        self.email = email
        self.password = password
        self.temple_id = temple_id
        self.force_rank = force_rank
        self.midi_count = midi_count
        self.is_active = is_active
        self.joined_date = joined_date

    
    def new_user_obj():
        return Users("", "", "", None, 'Youngling', 0, True, datetime.today().date())


class UsersSchema(ma.Schema):
    class Meta:
        fields = ['user_id', 'username', 'email', 'force_rank', 'midi_count', 'is_active', 'joined_date', 'temple', 'lightsabers', 'padawan', 'master', 'auth']

    user_id = ma.fields.UUID()
    username = ma.fields.String(required=True)
    email = ma.fields.String(required=True)
    force_rank = ma.fields.String(required=True, dump_default='Youngling')
    midi_count = ma.fields.Integer()
    is_active = ma.fields.Boolean(dump_default=True)
    joined_date = ma.fields.Date(dump_default=datetime.today().date())

    temple = ma.fields.Nested("TemplesSchema", exclude=['users'])
    lightsabers = ma.fields.Nested("LightsabersSchema", many=True, exclude=['owner'])
    padawan = ma.fields.Nested("PadawansSchema", exclude=['user'])
    master = ma.fields.Nested("MastersSchema", exclude=['user'])
    auth = ma.fields.Nested("AuthTokensSchema", exclude=['user'])
    


user_schema = UsersSchema()
users_schema = UsersSchema(many=True)