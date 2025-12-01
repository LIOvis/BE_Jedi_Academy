from flask import jsonify, request
from sqlalchempy import or_

from models.padawan import Padawans, padawan_schema, padawans_schema
from lib.authenticate import authenticate_return_auth
from util.reflection import populate_object
from models.master import Masters
from models.user import Users
from db import db


@authenticate_return_auth
def add_padawan(auth_info):
    if auth_info.user.force_rank not in ['Master', 'Council Member', 'Grandmaster']:
        post_data = request.form if request.form else request.json
        padawan_user_query = db.session.query(Users).filter(Users.user_id == post_data.get('user_id')).first()


        if not padawan_user_query:
            return({"message": "user not found"}), 404
        

        if auth_info.user.force_rank == 'Master' and auth_info.user.temple_id and padawan_user_query.temple_id and padawan_user_query.temple_id != auth_info.user.temple_id:
            return jsonify({"message": "unable to add padawan to another temple"}), 403
        
        if 'master_id' in post_data:
            master_query = db.session.query(Masters).filter(Masters.master_id == post_data.get('master_id'))

            if len(master_query.padawans) >= master_query.max_padawans:
                return jsonify({"message": "master cannot mentor more padawans"}), 400

            if padawan_user_query.temple_id and master_query.user.temple_id and padawan_user_query.temple_id != master_query.user.temple_id:
                return jsonify({"message": "padawan cannot be assigned to a master from a different temple"}), 400

        new_padawan = Padawans.new_padawan_obj()

        populate_object(new_padawan, post_data)

        try:
            db.session.add(new_padawan)
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to add padawan"}), 400
        
        return jsonify({"message": "padawan added", "result": padawan_schema.dump(new_padawan)}), 201

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def get_all_padawans(auth_info):
    if auth_info.user.force_rank not in ['Master', 'Council Member', 'Grandmaster']:
        query = db.session.query(Padawans).all()

        if auth_info.user.force_rank == 'Master':
            query = db.session.query(Padawans).filter(or_(Padawans.user.temple_id == auth_info.user.temple_id, Padawans.user.temple == None)).all()

        return jsonify({"message": "padawans found", "results": padawans_schema.dump(query)}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def get_padawan_by_id(padawan_id, auth_info):
    if auth_info.user.force_rank not in ['Master', 'Council Member', 'Grandmaster']:
        query = db.session.query(Padawans).filter(Padawans.padawan_id == padawan_id).first()

        if auth_info.user.force_rank == 'Master':
            query = db.session.query(Padawans).filter(Padawans.padawan_id == padawan_id, Padawans.user.temple_id == auth_info.user.temple_id).first()

        if not query:
            return jsonify({"message": "padawan not found"}), 404

        return jsonify({"message": "padawan found", "result": padawan_schema.dump(query)}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def update_padawan_by_id(padawan_id, auth_info):
    if auth_info.user.force_rank not in ['Master', 'Council Member', 'Grandmaster']:
        post_data = request.form if request.form else request.json
        query = db.session.query(Padawans).filter(Padawans.padawan_id == padawan_id).first()

        if not query:
            return jsonify({"message": "padawan not found"}), 404
        
        if auth_info.user.force_rank == 'Master' and query.master_id and query.master_id != auth_info.user.master.master_id:
            return jsonify({"message": "cannot update another master's padawan"}), 403
            
        populate_object(query, post_data)

        try:
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to update padawan"}), 400

        return jsonify({"message": "padawan updated", "result": padawan_schema.dump(query)}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def delete_padawan_by_id(padawan_id, auth_info):
    if auth_info.user.force_rank in ['Council Member', 'Grandmaster']:
        query = db.session.query(Padawans).filter(Padawans.padawan_id == padawan_id).first()

        if not query:
            return jsonify({"message": "padawan not found"}), 404
        
        try:
            db.session.delete(query)
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to delete padawan"}), 400

        return jsonify({"message": "padawan deleted"}), 200

    return jsonify({"message": "forbidden: higher force rank required"}), 403