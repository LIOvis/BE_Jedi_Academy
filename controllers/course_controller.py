from flask import jsonify, request

from models.course import Courses, course_schema, courses_schema
from lib.authenticate import authenticate, authenticate_return_auth
from util.reflection import populate_object
from db import db


@authenticate
def add_course():
    post_data = request.form if request.form else request.json

    new_course = Courses.new_course_obj()

    populate_object(new_course, post_data)

    try:
        db.session.add(new_course)
        db.session.commit()

    except:
        db.session.rollback()
        return jsonify({"message": "unable to add course"}), 400
    
    return jsonify({"message": "course added", "result": course_schema.dump(new_course)}), 201


@authenticate
def get_all_courses():
    query = db.session.query(Courses).all()

    return jsonify({"message": "courses found", "results": courses_schema.dump(query)}), 200


@authenticate
def get_course_by_id(course_id):
    query = db.session.query(Courses).filter(Courses.course_id == course_id).first()

    if not query:
        return jsonify({"message": "course not found"}), 404

    return jsonify({"message": "course found", "result": course_schema.dump(query)}), 200


@authenticate
def update_course_by_id(course_id):
    post_data = request.form if request.form else request.json
    query = db.session.query(Courses).filter(Courses.course_id == course_id).first()

    if not query:
        return jsonify({"message": "course not found"}), 404
    
    populate_object(query, post_data)

    try:
        db.session.commit()

    except:
        db.session.rollback()
        return jsonify({"message": "unable to update course"}), 400

    return jsonify({"message": "course updated", "result": course_schema.dump(query)}), 200


@authenticate
def delete_course_by_id(course_id):
    query = db.session.query(Courses).filter(Courses.course_id == course_id).first()

    if not query:
        return jsonify({"message": "course not found"}), 404
    
    try:
        db.session.delete(query)
        db.session.commit()

    except:
        db.session.rollback()
        return jsonify({"message": "unable to delete course"}), 400

    return jsonify({"message": "course deleted"}), 200