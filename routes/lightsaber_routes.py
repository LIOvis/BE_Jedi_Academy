from flask import Blueprint

import controllers

lightsaber = Blueprint('lightsaber', __name__)

@lightsaber.route('/lightsaber', methods=['POST'])
def add_lightsaber_route():
    return controllers.add_lightsaber()

@lightsaber.route('/lightsabers', methods=['GET'])
def get_all_lightsabers_route():
    return controllers.get_all_lightsabers()

@lightsaber.route('/lightsaber/<lightsaber_id>', methods=['GET'])
def get_lightsaber_by_id_route(lightsaber_id):
    return controllers.get_lightsaber_by_id(lightsaber_id)

@lightsaber.route('/lightsaber/<lightsaber_id>', methods=['PUT'])
def update_lightsaber_by_id_route(lightsaber_id):
    return controllers.update_lightsaber_by_id(lightsaber_id)

@lightsaber.route('/lightsaber/delete/<lightsaber_id>', methods=['DELETE'])
def delete_lightsaber_by_id_route(lightsaber_id):
    return controllers.delete_lightsaber_by_id(lightsaber_id)