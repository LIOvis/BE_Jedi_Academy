from flask import jsonify, request

from models.crystal import Crystals, crystal_schema, crystals_schema
from lib.authenticate import authenticate, authenticate_return_auth
from util.reflection import populate_object
from db import db


@authenticate_return_auth
def add_crystal(auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grandmaster']:
        post_data = request.form if request.form else request.json

        new_crystal = Crystals.new_crystal_obj()

        populate_object(new_crystal, post_data)

        try:
            db.session.add(new_crystal)
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to add crystal"}), 400
        
        return jsonify({"message": "crystal added", "result": crystal_schema.dump(new_crystal)}), 201

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def get_all_crystals(auth_info):
    if auth_info.user.force_rank != 'Youngling':
        query = db.session.query(Crystals).all()

        return jsonify({"message": "crystals found", "results": crystals_schema.dump(query)}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def get_crystal_by_id(crystal_id, auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grandmaster']:
        query = db.session.query(Crystals).filter(Crystals.crystal_id == crystal_id).first()

        if not query:
            return jsonify({"message": "crystal not found"}), 404

        return jsonify({"message": "crystal found", "result": crystal_schema.dump(query)}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def update_crystal_by_id(crystal_id, auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grandmaster']:
        post_data = request.form if request.form else request.json
        query = db.session.query(Crystals).filter(Crystals.crystal_id == crystal_id).first()

        if not query:
            return jsonify({"message": "crystal not found"}), 404
        
        populate_object(query, post_data)

        try:
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to update crystal"}), 400

        return jsonify({"message": "crystal updated", "result": crystal_schema.dump(query)}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def delete_crystal_by_id(crystal_id, auth_info):
    if auth_info.user.force_rank == 'Grandmaster':
        query = db.session.query(Crystals).filter(Crystals.crystal_id == crystal_id).first()

        if not query:
            return jsonify({"message": "crystal not found"}), 404
        
        try:
            db.session.delete(query)
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to delete crystal"}), 400

        return jsonify({"message": "crystal deleted"}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403