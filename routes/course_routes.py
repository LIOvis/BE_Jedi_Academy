from flask import Blueprint

import controllers

course = Blueprint('course', __name__)

@course.route('/course', methods=['POST'])
def add_course_route():
    return controllers.add_course()

@course.route('/courses', methods=['GET'])
def get_all_courses_route():
    return controllers.get_all_courses()

@course.route('/course/<course_id>', methods=['GET'])
def get_course_by_id_route(course_id):
    return controllers.get_course_by_id(course_id)

@course.route('/course/<course_id>', methods=['PUT'])
def update_course_by_id_route(course_id):
    return controllers.update_course_by_id(course_id)

@course.route('/course/delete/<course_id>', methods=['DELETE'])
def delete_course_by_id_route(course_id):
    return controllers.delete_course_by_id(course_id)