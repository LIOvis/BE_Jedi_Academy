from flask import jsonify, request

from models.lightsaber import Lightsabers, lightsaber_schema, lightsabers_schema
from lib.authenticate import authenticate, authenticate_return_auth
from util.reflection import populate_object
from models.crystal import Crystals
from db import db


@authenticate_return_auth
def add_lightsaber(auth_info):
    if auth_info.user.force_rank != 'Youngling':
        post_data = request.form if request.form else request.json

        if 'owner_id' in post_data and auth_info.user_id != post_data.get('owner_id'):
            return jsonify({"message": "cannot add a lightsaber for another user"}), 400
        
        if 'crystal_id' in post_data:
            crystal_query = db.session.query(Crystals).filter(Crystals.crystal_id == post_data.get('crystal_id')).first()

            if not crystal_query:
                return jsonify({"message": "crystal not found"}), 404
            
            if auth_info.user.force_rank == 'Padawan' and crystal_query.rarity_level != 'Low':
                return jsonify({"message": "forbidden: higher force rank required to use a crystal of Moderate or High rarity"}), 403
            
            if auth_info.user.force_rank == 'Knight' and crystal_query.rarity_level == 'High':
                return jsonify({"message": "forbidden: higher force rank required to use a crystal of High rarity"}), 403
        
        new_lightsaber = Lightsabers.new_lightsaber_obj()

        populate_object(new_lightsaber, post_data)

        new_lightsaber.owner_id = str(auth_info.user_id)

        try:
            db.session.add(new_lightsaber)
            db.session.commit()

        except Exception as e:
            db.session.rollback()
            return jsonify({"message": "unable to add lightsaber", "error": str(e)}), 400
        
        return jsonify({"message": "lightsaber added", "result": lightsaber_schema.dump(new_lightsaber)}), 201
    
    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def get_all_lightsabers(auth_info):
    if auth_info.user.force_rank in ['Council Member', 'Grand Master']:

        query = db.session.query(Lightsabers).all()

        return jsonify({"message": "lightsabers found", "results": lightsabers_schema.dump(query)}), 200
    
    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def get_lightsaber_by_id(saber_id, auth_info):
    query = db.session.query(Lightsabers).filter(Lightsabers.saber_id == saber_id).first()

    if not query:
        return jsonify({"message": "lightsaber not found"}), 404
    
    if auth_info.user.user_id != query.owner_id or auth_info.user.force_rank not in ['Council Member', 'Grand Master']:
        return jsonify({"message": "forbidden: higher force rank required"}), 403

    return jsonify({"message": "lightsaber found", "result": lightsaber_schema.dump(query)}), 200


@authenticate_return_auth
def update_lightsaber_by_id(saber_id, auth_info):
    post_data = request.form if request.form else request.json
    query = db.session.query(Lightsabers).filter(Lightsabers.saber_id == saber_id).first()

    if not query:
        return jsonify({"message": "lightsaber not found"}), 404
    
    if auth_info.user.user_id != query.owner_id or auth_info.user.force_rank not in ['Council Member', 'Grand Master']:
        return jsonify({"message": "forbidden: higher force rank required"}), 403
    
    if 'owner_id' in post_data and auth_info.user.force_rank not in ['Council Member', 'Grand Master']:
        return jsonify({"message": "forbidden: higher force rank required to change ownership"}), 403
    
    if 'crystal_id' in post_data:
        crystal_query = db.session.query(Crystals).filter(Crystals.crystal_id == post_data.get('crystal_id')).first()

        if not crystal_query:
            return jsonify({"message": "crystal not found"}), 404
        
        if auth_info.user.force_rank == 'Padawan' and crystal_query.rarity_level != 'Low':
            return jsonify({"message": "forbidden: higher force rank required to use a crystal of Moderate or High rarity"}), 403
        
        if auth_info.user.force_rank == 'Knight' and crystal_query.rarity_level == 'High':
            return jsonify({"message": "forbidden: higher force rank required to use a crystal of High rarity"}), 403
    
    populate_object(query, post_data)

    try:
        db.session.commit()

    except:
        db.session.rollback()
        return jsonify({"message": "unable to update lightsaber"}), 400

    return jsonify({"message": "lightsaber updated", "result": lightsaber_schema.dump(query)}), 200


@authenticate_return_auth
def delete_lightsaber_by_id(saber_id, auth_info):
    query = db.session.query(Lightsabers).filter(Lightsabers.saber_id == saber_id).first()

    if auth_info.user.user_id != query.owner_id or auth_info.user.force_rank not in ['Council Member', 'Grand Master']:
        return jsonify({"message": "forbidden: higher force rank required"}), 403
    
    if not query:
        return jsonify({"message": "lightsaber not found"}), 404
    
    try:
        db.session.delete(query)
        db.session.commit()

    except:
        db.session.rollback()
        return jsonify({"message": "unable to delete lightsaber"}), 400

    return jsonify({"message": "lightsaber deleted"}), 200