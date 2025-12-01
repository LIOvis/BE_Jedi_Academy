from dateutil.relativedelta import relativedelta
from flask import request, jsonify
from datetime import datetime

from models.padawan_course_xref import PadawansCourses, padawan_course_schema
from lib.authenticate import authenticate_return_auth
from util.reflection import populate_object
from models.padawan import Padawans
from models.course import Courses
from db import db

@authenticate_return_auth
def enroll_padawan(auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grand Master']:
        post_data = request.form if request.form else request.json

        if 'course_id' not in post_data or 'padawan_id' not in post_data:
            return jsonify({"message": "course_id and padawan_id are required"}), 400
        
        course_query = db.session.query(Courses).filter(Courses.course_id == post_data.get('course_id')).first()

        padawan_query = db.session.query(Padawans).filter(Padawans.padawan_id == post_data.get('padawan_id')).first()


        if not course_query:
            return jsonify({"message": "course not found"}), 404

        if not padawan_query:
            return jsonify({"message": "padawan not found"}), 404
        
        active_padawans = 0
        
        if course_query.padawans:
            active_padawans = len(db.session.query(PadawansCourses).filter(PadawansCourses.course_id == post_data.get('course_id'), PadawansCourses.padawan.user.is_active == True, PadawansCourses.completion_date < datetime.today().date()).all())
        
        if not course_query.instructor_id:
            return jsonify({"message": "cannot enroll a padawan in a course without an instructor"}), 400
        
        if auth_info.user.force_rank == 'Master' and padawan_query.master_id and padawan_query.master_id != auth_info.user.master.master_id and course_query.instructor_id != auth_info.user.master.master_id:
            return jsonify({"message": "cannot enroll another master's padawan in another instructor's course"}), 403

        if 'completion_date' in post_data:
            return jsonify({"message: completion_date is auto calculated"}), 400
        
        if course_query.difficulty == 'Low' and padawan_query.user.midi_count < 1000:
            return jsonify({"message": "padawan must have a midichlorian cound of at least 1000 to enroll in a Low difficulty course"}), 400
        
        if course_query.difficulty == 'Moderate' and padawan_query.user.midi_count < 1200:
            return jsonify({"message": "padawan must have a midichlorian cound of at least 1200 to enroll in a Moderate difficulty course"}), 400
        
        if course_query.difficulty == 'High' and padawan_query.user.midi_count < 1400:
            return jsonify({"message": "padawan must have a midichlorian cound of at least 1400 to enroll in a High difficulty course"}), 400

        if active_padawans >= course_query.max_students:
            return jsonify({"message": "cannot enroll padawan in course: course's max active students has been reached"}), 400
        
        new_enrollment = PadawansCourses.new_padawan_course_obj()

        populate_object(new_enrollment, post_data)

        if 'enrollment_date' not in post_data:
            new_enrollment.enrollment_date = datetime.today().date()

        enrollment_date = new_enrollment.enrollment_date

        completion_date = enrollment_date + relativedelta(weeks=course_query.duration_weeks)

        new_enrollment.completion_date = completion_date

        try:
            db.session.add(new_enrollment)
            db.session.commit()

        except Exception as e:
            db.session.rollback()
            return jsonify({"message": "unable to enroll padawan in course", "error": str(e)}), 400
        
        return jsonify({"message": "padawan enrolled in course", "result": padawan_course_schema.dump(new_enrollment)}), 201
    
    return jsonify({"message": "forbidden: higher force rank required"}), 403


@authenticate_return_auth
def unenroll_padawan(padawan_id, course_id, auth_info):
    if auth_info.user.force_rank in ['Master', 'Council Member', 'Grand Master']:
        query = db.session.query(PadawansCourses).filter(PadawansCourses.padawan_id == padawan_id, PadawansCourses.course_id == course_id).first()

        if not query:
            return jsonify({"message": "enrollment record not found"}), 404
    
        if auth_info.user.force_rank == 'Master' and (auth_info.user.master.master_id != query.padawan.master_id or auth_info.user.master.master_id != query.course.instructor_id):
            return jsonify({"message": "forbidden: higher force rank required to delete the enrollment record of another master's padawan from another instructor's course"}), 403
        
        try:
            db.session.delete(query)
            db.session.commit()

        except:
            db.session.rollback()
            return jsonify({"message": "could not delete enrollment record"}), 400
        
        return jsonify({"message": "enrollment record deleted"}), 200
    
    return jsonify({"message": "forbidden: higher force rank required"}), 403
