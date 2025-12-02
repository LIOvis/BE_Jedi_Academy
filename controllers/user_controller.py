from flask_bcrypt import generate_password_hash
from flask import jsonify, request

from models.user import Users, user_schema, users_schema
from lib.authenticate import authenticate_return_auth
from util.reflection import populate_object
from db import db


force_ranks = ['Youngling', 'Council Member', 'Grand Master']

def add_user():
    post_data = request.form if request.form else request.json

    new_user = Users.new_user_obj()
    
    if 'force_rank' in post_data and post_data.get('force_rank') not in force_ranks:
        return jsonify({"message": f"force rank must be in [{', '.join(force_ranks)}] (case sensitive). to become a Padawan, a user must be promoted from a Youngling. to become a Knight, a user must be promoted from a Padawan. to become a Master, a user must be promoted from a Knight"}), 400

    populate_object(new_user, post_data)

    new_user.password = generate_password_hash(new_user.password).decode('utf8')

    try:
        db.session.add(new_user)
        db.session.commit()

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "unable to add user", "error": str(e)}), 400
    
    return jsonify({"message": "user added", "result": user_schema.dump(new_user)}), 201


@authenticate_return_auth
def get_all_users(auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grand Master']:
        query = db.session.query(Users).all()

        if auth_info.user.force_rank == 'Master':
            query = db.session.query(Users).filter(Users.temple_id == auth_info.user.temple_id).all()

        return jsonify({"message": "users found", "results": users_schema.dump(query)}), 200
    
    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def get_user_by_id(user_id, auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grand Master']:
        query = db.session.query(Users).filter(Users.user_id == user_id).first()

        if auth_info.user.force_rank == 'Master':
            query = db.session.query(Users).filter(Users.user_id == user_id, Users.temple_id == auth_info.user.temple_id).first()

        if not query:
            return jsonify({"message": "user not found"}), 404

        return jsonify({"message": "user found", "result": user_schema.dump(query)}), 200
    
    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def get_user_profile(auth_info):
    query = db.session.query(Users).filter(Users.user_id == auth_info.user.user_id).first()

    return jsonify({"message": "user found", "result": user_schema.dump(query)}), 200


@authenticate_return_auth
def update_user_by_id(user_id, auth_info):
    if auth_info.user.force_rank in ['Council Member', 'Grand Master'] or user_id == auth_info.user.user_id:
        post_data = request.form if request.form else request.json
        query = db.session.query(Users).filter(Users.user_id == user_id).first()

        if not query:
            return jsonify({"message": "user not found"}), 404
        
        if not auth_info.user.force_rank in ['Council Member', 'Grand Master'] and 'force_rank' in post_data:
            return jsonify({"message": "forbidden: higher force rank required to change force rank"}), 403
        
        if auth_info.user.force_rank == 'Council Member' and 'force_rank' in post_data:
            if post_data.get('force_rank') in ['Council Member', 'Grand Master']:
                return jsonify({"message": "forbidden: higher force rank required to change force rank to Council Member or Grand Master"}), 403
            
            if query.force_rank == 'Master':
                return jsonify({"message": "forbidden: higher force rank required to change force rank of Master"}), 403
        
        if 'force_rank' in post_data and post_data.get('force_rank') not in force_ranks:
            return jsonify({"message": f"force rank must be in [{','.join(force_ranks)}] (case sensitive). to become a Padawan, a user must be promoted from a Youngling. to become a Master, a user must be promoted from a Knight"}), 400
        
        populate_object(query, post_data)

        try:
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to update user"}), 400

        return jsonify({"message": "user updated", "result": user_schema.dump(query)}), 200
    
    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def delete_user_by_id(user_id, auth_info):
    if auth_info.user.force_rank == 'Grand Master':
        query = db.session.query(Users).filter(Users.user_id == user_id).first()

        if not query:
            return jsonify({"message": "user not found"}), 404
        
        try:
            db.session.delete(query)
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to delete user"}), 400

        return jsonify({"message": "user deleted"}), 200
    
    return jsonify({"message": "forbidden: higher force rank required"}), 403