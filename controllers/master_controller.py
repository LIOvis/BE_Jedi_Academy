from flask import jsonify, request

from models.master import Masters, master_schema, masters_schema
from lib.authenticate import authenticate, authenticate_return_auth
from util.reflection import populate_object
from db import db


@authenticate
def add_master():
    post_data = request.form if request.form else request.json

    new_master = Masters.new_master_obj()

    populate_object(new_master, post_data)

    try:
        db.session.add(new_master)
        db.session.commit()

    except:
        db.session.rollback()
        return jsonify({"message": "unable to add master"}), 400
    
    return jsonify({"message": "master added", "result": master_schema.dump(new_master)}), 201


@authenticate
def get_all_masters():
    query = db.session.query(Masters).all()

    return jsonify({"message": "masters found", "results": masters_schema.dump(query)}), 200


@authenticate
def get_master_by_id(master_id):
    query = db.session.query(Masters).filter(Masters.master_id == master_id).first()

    if not query:
        return jsonify({"message": "master not found"}), 404

    return jsonify({"message": "master found", "result": master_schema.dump(query)}), 200


@authenticate
def update_master_by_id(master_id):
    post_data = request.form if request.form else request.json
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


@authenticate
def delete_master_by_id(master_id):
    query = db.session.query(Masters).filter(Masters.master_id == master_id).first()

    if not query:
        return jsonify({"message": "master not found"}), 404
    
    try:
        db.session.delete(query)
        db.session.commit()

    except:
        db.session.rollback()
        return jsonify({"message": "unable to delete master"}), 400

    return jsonify({"message": "master deleted"}), 200