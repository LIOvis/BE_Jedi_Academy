from sqlalchemy.dialects.postgresql import UUID
import marshmallow as ma
import uuid

from db import db


class AuthTokens(db.Model):
    __tablename__ = 'AuthTokens'

    auth_token = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = db.Column(UUID(as_uuid=True), db.ForeignKey('Users.user_id'), nullable=False)
    expiration = db.Column(db.DateTime(), nullable=False)

    user = db.relationship('Users', back_populates='auth', uselist=False, cascade="all, delete-orphan")


    def __init__(self, user_id, expiration):
        self.user_id = user_id
        self.expiration = expiration


class AuthTokensSchema(ma.Schema):
    class Meta:
        fields = ['auth_token', 'user', 'expiration']

    auth_token = ma.fields.UUID()
    expiration = ma.fields.DateTime(required=True)

    user = ma.fields.Nested('UsersSchema', only=['user_id', 'email', 'force_rank'])


auth_token_schema = AuthTokensSchema()