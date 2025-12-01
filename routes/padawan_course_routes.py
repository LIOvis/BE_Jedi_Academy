from flask import Blueprint

import controllers

enroll = Blueprint('enroll', __name__)

@enroll.route('/enrollment', methods=["POST"])
def enroll_padawan_route():
    return controllers.enroll_padawan()

@enroll.route('/enrollment/<padawan_id>/<course_id>', methods=["DELETE"])
def unenroll_padawan_route(padawan_id, course_id):
    return controllers.unenroll_padawan(padawan_id, course_id)