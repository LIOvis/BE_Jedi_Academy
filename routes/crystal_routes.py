from flask import Blueprint

import controllers

crystal = Blueprint('crystal', __name__)

@crystal.route('/crystal', methods=['POST'])
def add_crystal_route():
    return controllers.add_crystal()

@crystal.route('/crystals', methods=['GET'])
def get_all_crystals_route():
    return controllers.get_all_crystals()

@crystal.route('/crystal/<crystal_id>', methods=['GET'])
def get_crystal_by_id_route(crystal_id):
    return controllers.get_crystal_by_id(crystal_id)

@crystal.route('/crystal/<crystal_id>', methods=['PUT'])
def update_crystal_by_id_route(crystal_id):
    return controllers.update_crystal_by_id(crystal_id)

@crystal.route('/crystal/delete/<crystal_id>', methods=['DELETE'])
def delete_crystal_by_id_route(crystal_id):
    return controllers.delete_crystal_by_id(crystal_id)