from flask import jsonify, request

from models.master import Masters, master_schema, masters_schema
from lib.authenticate import authenticate, authenticate_return_auth
from util.reflection import populate_object
from models.user import Users
from db import db


@authenticate_return_auth
def add_master(auth_info):
    if auth_info.user.force_rank in ['Council Member', 'Grand Master']:
        post_data = request.form if request.form else request.json

        user_query = db.session.query(Users).filter(Users.user_id == post_data.get('user_id')).first()

        if not user_query:
            return jsonify({"message": "user not found"}), 404
        
        if user_query.force_rank not in ['Youngling', 'Padawan']:
            if user_query.force_rank == 'Knight':
                user_query.force_rank = 'Master'

            new_master = Masters.new_master_obj()

            populate_object(new_master, post_data)

            try:
                db.session.add(new_master)
                db.session.commit()

            except:
                db.session.rollback()
                return jsonify({"message": "unable to add master"}), 400
            
            return jsonify({"message": "master added", "result": master_schema.dump(new_master)}), 201
        
        return jsonify({"message": "user must have a force rank of at least Knight to be promoted to Master"}), 400
    
    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def get_all_masters(auth_info):
    if auth_info.user.force_rank != 'Youngling':
        query = db.session.query(Masters).all()

        return jsonify({"message": "masters found", "results": masters_schema.dump(query)}), 200
    
    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def get_master_by_id(master_id, auth_info):
    if auth_info.user.force_rank != 'Youngling':
        query = db.session.query(Masters).filter(Masters.master_id == master_id).first()

        if not query:
            return jsonify({"message": "master not found"}), 404

        return jsonify({"message": "master found", "result": master_schema.dump(query)}), 200
    
    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def update_master_by_id(master_id, auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grand Master']:
        post_data = request.form if request.form else request.json

        if auth_info.user.force_rank == 'Master':
            if not auth_info.user.master or auth_info.user.master_id != master_id:
                return jsonify({"message": "forbidden: higher force rank required to update another master"}), 403
            
        if auth_info.user.force_rank != 'Grand Master' and 'force_rank' in post_data:
            return jsonify({"message": "forbidden: higher force rank required to update master's force rank"}), 403

        query = db.session.query(Masters).filter(Masters.master_id == master_id).first()

        if not query:
            return jsonify({"message": "master not found"}), 404
        
        populate_object(query, post_data)

        try:
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to update master"}), 400

        return jsonify({"message": "master updated", "result": master_schema.dump(query)}), 200
    
    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def delete_master_by_id(master_id, auth_info):
    if auth_info.user.force_rank == 'Grand Master':
        query = db.session.query(Masters).filter(Masters.master_id == master_id).first()

        if not query:
            return jsonify({"message": "master not found"}), 404
        
        user_master_query = db.session.query(Users).filter(Users.user_id == query.user_id).first()

        user_master_query.force_rank = "Knight"
        
        try:
            db.session.delete(query)
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to delete master"}), 400

        return jsonify({"message": "master deleted"}), 200
    
    return jsonify({"message": "forbidden: higher force rank required"}), 403
