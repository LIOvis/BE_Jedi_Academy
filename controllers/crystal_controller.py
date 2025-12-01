from flask import jsonify, request

from models.crystal import Crystals, crystal_schema, crystals_schema
from lib.authenticate import authenticate, authenticate_return_auth
from util.reflection import populate_object
from db import db


@authenticate_return_auth
def add_crystal(auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grand Master']:
        post_data = request.form if request.form else request.json

        if 'rarity_level' in post_data and post_data.get('rarity_level') not in ['Low', 'Moderate', 'High']:
            return jsonify({"message": "rarity level must be in [Low, Moderate, High] (case sensitive)"}), 400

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

        if auth_info.user.force_rank == 'Padawan':
            query = db.session.query(Crystals).filter(Crystals.rarity_level != 'High').all()

        return jsonify({"message": "crystals found", "results": crystals_schema.dump(query)}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def get_crystasl_by_rarity_level(rarity_level, auth_info):
    if auth_info.user.force_rank != 'Youngling':
        if auth_info.user.force_rank == 'Padawan' and rarity_level == 'High':
            return jsonify({"message": "forbidden: padawans cannot view crystals of High rarity"}), 403

        query = db.session.query(Crystals).filter(Crystals.rarity_level == rarity_level).all()

        if not query:
            return jsonify({"message": "crystals not found"}), 404

        return jsonify({"message": "crystals found", "results": crystals_schema.dump(query)}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403

@authenticate_return_auth
def get_crystal_by_id(crystal_id, auth_info):
    if auth_info.user.force_rank != 'Youngling':
        query = db.session.query(Crystals).filter(Crystals.crystal_id == crystal_id).first()

        if not query:
            return jsonify({"message": "crystal not found"}), 404

        if auth_info.user.force_rank == 'Padawan' and query.rarity_level == 'High':
            return jsonify({"message": "forbidden: padawans cannot view crystals of High rarity"}), 403

        return jsonify({"message": "crystal found", "result": crystal_schema.dump(query)}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def update_crystal_by_id(crystal_id, auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grand Master']:
        post_data = request.form if request.form else request.json
        query = db.session.query(Crystals).filter(Crystals.crystal_id == crystal_id).first()

        if not query:
            return jsonify({"message": "crystal not found"}), 404
        
        if 'rarity_level' in post_data and post_data.get('rarity_level') not in ['Low', 'Moderate', 'High']:
            return jsonify({"message": "rarity level must be in [Low, Moderate, High] (case sensitive)"}), 400
        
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
    if auth_info.user.force_rank == 'Grand Master':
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