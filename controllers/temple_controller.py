from flask import jsonify, request

from models.temple import Temples, temple_schema, temples_schema
from lib.authenticate import authenticate, authenticate_return_auth
from util.reflection import populate_object
from db import db


@authenticate_return_auth
def add_temple(auth_info):
    if auth_info.user.force_rank == 'Grand Master':
        post_data = request.form if request.form else request.json

        new_temple = Temples.new_temple_obj()

        populate_object(new_temple, post_data)

        try:
            db.session.add(new_temple)
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to add temple"}), 400
        
        return jsonify({"message": "temple added", "result": temple_schema.dump(new_temple)}), 201
    
    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def get_all_temples(auth_info):
    if auth_info.user.force_rank in ['Council Member', 'Grand Master']:
        query = db.session.query(Temples).all()

        return jsonify({"message": "temples found", "results": temples_schema.dump(query)}), 200
    
    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def get_temple_by_id(temple_id, auth_info):
    if auth_info.user.force_rank in ['Council Member', 'Grand Master']:
        query = db.session.query(Temples).filter(Temples.temple_id == temple_id).first()

        if not query:
            return jsonify({"message": "temple not found"}), 404

        return jsonify({"message": "temple found", "result": temple_schema.dump(query)}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def update_temple_by_id(temple_id, auth_info):
    if auth_info.user.force_rank == 'Grand Master':
        post_data = request.form if request.form else request.json
        query = db.session.query(Temples).filter(Temples.temple_id == temple_id).first()

        if not query:
            return jsonify({"message": "temple not found"}), 404
        
        populate_object(query, post_data)

        try:
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to update temple"}), 400

        return jsonify({"message": "temple updated", "result": temple_schema.dump(query)}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def delete_temple_by_id(temple_id, auth_info):
    if auth_info.user.force_rank == 'Grand Master':
        query = db.session.query(Temples).filter(Temples.temple_id == temple_id).first()

        if not query:
            return jsonify({"message": "temple not found"}), 404
        
        try:
            db.session.delete(query)
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to delete temple"}), 400

        return jsonify({"message": "temple deleted"}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403