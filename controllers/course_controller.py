from flask import jsonify, request

from models.course import Courses, course_schema, courses_schema
from lib.authenticate import authenticate_return_auth
from util.reflection import populate_object
from models.master import Masters
from db import db


@authenticate_return_auth
def add_course(auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grand Master']:
        post_data = request.form if request.form else request.json
        instructor_query = False

        if 'instructor_id' in post_data:
            if auth_info.user.force_rank == 'Master' and auth_info.user.master.master_id != post_data.get('instructor_id'): 
                return jsonify({"message": "forbidden: higher force rank required to add another master as an instructor"}), 403
            
            instructor_query = db.session.query(Masters).filter(Masters.master_id == post_data.get('instructor_id')).first()

            if not instructor_query:
                return jsonify({"message": "master not found"}), 404
            
            
        if 'difficulty' in post_data:
            if post_data.get('difficulty') not in ['Low', 'Moderate', 'High']:
                return jsonify({"message": "difficulty must be in [Low, Moderate, High] (case sensitive)"}), 400

        if 'duration_weeks' in post_data:
            if post_data.get('duration_weeks') > 24 or post_data.get('duration_weeks') < 4:
                return jsonify({"message": "duration_weeks cannot be less than 4 or greater than 24"}), 400
        
        if 'max_students' in post_data:
            if post_data.get('max_students') < 1 or post_data.get('max_students') > 100:
                return jsonify({"message": "max_students cannot be less than 1 or greater than 100"}), 400

        if instructor_query:
            if ('difficulty' not in post_data or post_data.get('difficulty') == 'Low') and instructor_query.user.midi_count < 1000:
                return jsonify({"message": "instructor must have a midichlorian count of at least 1000 to teach a Low difficulty course"}), 400
            
            if ('difficulty' not in post_data or post_data.get('difficulty') == 'Moderate') and instructor_query.user.midi_count < 1200:
                return jsonify({"message": "instructor must have a midichlorian count of at least 1200 to teach a Moderate difficulty course"}), 400
            
            if ('difficulty' not in post_data or post_data.get('difficulty') == 'High') and instructor_query.user.midi_count < 1400:
                return jsonify({"message": "instructor must have a midichlorian count of at least 1400 to teach a High difficulty course"}), 400
            

        new_course = Courses.new_course_obj()

        populate_object(new_course, post_data)


        try:
            db.session.add(new_course)
            db.session.commit()

        except Exception as e:
            db.session.rollback()
            return jsonify({"message": "unable to add course", "error": str(e)}), 400
        
        return jsonify({"message": "course added", "result": course_schema.dump(new_course)}), 201
    
    return jsonify({"message": "higher force rank required"}), 403


@authenticate_return_auth
def get_all_courses(auth_info):
    if auth_info.user.force_rank != 'Youngling':
        query = db.session.query(Courses).all()

        return jsonify({"message": "courses found", "results": courses_schema.dump(query)}), 200
    
    return jsonify({"message": "higher force rank required"}), 403


@authenticate_return_auth
def get_courses_by_difficulty(difficulty, auth_info):
    if auth_info.user.force_rank != 'Youngling':
        if difficulty not in ['Low', 'Moderate', 'High']:
            return jsonify({"message": "course difficulty must be in [Low, Moderate, High] (case sensitive)"}), 400
        
        query = db.session.query(Courses).filter(Courses.difficulty == difficulty).all()

        return jsonify({"message": "courses found", "results": courses_schema.dump(query)}), 200
    
    return jsonify({"message": "higher force rank required"}), 403


@authenticate_return_auth
def get_course_by_id(course_id, auth_info):
    if auth_info.user.force_rank != 'Youngling':
        query = db.session.query(Courses).filter(Courses.course_id == course_id).first()

        if not query:
            return jsonify({"message": "course not found"}), 404

        return jsonify({"message": "course found", "result": course_schema.dump(query)}), 200
    
    return jsonify({"message": "higher force rank required"}), 403


@authenticate_return_auth
def update_course_by_id(course_id, auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grand Master']:
        post_data = request.form if request.form else request.json
        query = db.session.query(Courses).filter(Courses.course_id == course_id).first()
        
        if auth_info.user.force_rank == 'Master' and query.master_id and auth_info.user.master.master_id != query.master_id:
            return jsonify({"message": "forbidden: higher force rank required to update another master's course"}), 403

        if not query:
            return jsonify({"message": "course not found"}), 404
        
        if 'instructor_id' in post_data:
            if auth_info.user.force_rank == 'Master' and auth_info.user.master.master_id != post_data.get('instructor_id'): 
                return jsonify({"message": "forbidden: higher force rank required to add another master as an instructor"}), 403
            
            instructor_query = db.session.query(Masters).filter(Masters.master_id == post_data.get('instructor_id')).first()

            if not instructor_query:
                return jsonify({"message": "master not found"}), 404
            
        if 'difficulty' in post_data:
            if post_data.get('difficulty') not in ['Low', 'Moderate', 'High']:
                return jsonify({"message": "difficulty must be in [Low, Moderate, High] (case sensitive)"}), 400

        if 'duration_weeks' in post_data:
            if post_data.get('duration_weeks') > 24 or post_data.get('duration_weeks') < 4:
                return jsonify({"message": "duration_weeks cannot be less than 4 or greater than 24"}), 400
        
        if 'max_students' in post_data:
            if post_data.get('max_students') < 1 or post_data.get('max_students') > 100:
                return jsonify({"message": "max_students cannot be less than 1 or greater than 100"}), 400
            
        populate_object(query, post_data)

        instructor_query = db.session.query(Masters).filter(Masters.master_id == query.instructor_id)

        if query.difficulty == 'Low' and instructor_query.user.midi_count < 1000:
            return jsonify({"message": "instructor must have a midichlorian cound of at least 1000 to teach a Low difficulty course"}), 400
        
        if query.difficulty == 'Moderate' and instructor_query.user.midi_count < 1200:
            return jsonify({"message": "instructor must have a midichlorian cound of at least 1200 to teach a Moderate difficulty course"}), 400
        
        if query.difficulty == 'High' and instructor_query.user.midi_count < 1400:
            return jsonify({"message": "instructor must have a midichlorian cound of at least 1400 to teach a High difficulty course"}), 400

        try:
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to update course"}), 400

        return jsonify({"message": "course updated", "result": course_schema.dump(query)}), 200
    
    return jsonify({"message": "higher force rank required"}), 403


@authenticate_return_auth
def delete_course_by_id(course_id, auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grand Master']:
        query = db.session.query(Courses).filter(Courses.course_id == course_id).first()

        if auth_info.user.force_rank == 'Master' and query.master_id and auth_info.user.master.master_id != query.master_id:
            return jsonify({"message": "forbidden: higher force rank required to delete another master's course"}), 403

        if not query:
            return jsonify({"message": "course not found"}), 404

        
        try:
            db.session.delete(query)
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "unable to delete course"}), 400

        return jsonify({"message": "course deleted"}), 200
    
    return jsonify({"message": "higher force rank required"}), 403
    
