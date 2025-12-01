from flask import jsonify, request

from models.species import Species, species_schema, many_species_schema
from lib.authenticate import authenticate, authenticate_return_auth
from util.reflection import populate_object
from db import db


@authenticate_return_auth
def add_species(auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grand Master']:
        post_data = request.form if request.form else request.json

        new_species = Species.new_species_obj()

        populate_object(new_species, post_data)

        try:
            db.session.add(new_species)
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to add species"}), 400
        
        return jsonify({"message": "species added", "result": species_schema.dump(new_species)}), 201

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def get_all_species(auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grand Master']:
        query = db.session.query(Species).all()

        return jsonify({"message": "species found", "results": many_species_schema.dump(query)}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def get_species_by_id(species_id, auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grand Master']:
        query = db.session.query(Species).filter(Species.species_id == species_id).first()

        if not query:
            return jsonify({"message": "species not found"}), 404

        return jsonify({"message": "species found", "result": species_schema.dump(query)}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def update_species_by_id(species_id, auth_info):
    if auth_info.user.force_rank in ['Council Member', 'Grand Master']:
        post_data = request.form if request.form else request.json
        query = db.session.query(Species).filter(Species.species_id == species_id).first()

        if not query:
            return jsonify({"message": "species not found"}), 404
        
        populate_object(query, post_data)

        try:
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to update species"}), 400

        return jsonify({"message": "species updated", "result": species_schema.dump(query)}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def delete_species_by_id(species_id, auth_info):
    if auth_info.user.force_rank == 'Grand Master':
        query = db.session.query(Species).filter(Species.species_id == species_id).first()

        if not query:
            return jsonify({"message": "species not found"}), 404
        
        try:
            db.session.delete(query)
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to delete species"}), 400

        return jsonify({"message": "species deleted"}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403