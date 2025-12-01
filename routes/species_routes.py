from flask import Blueprint

import controllers

species = Blueprint('species', __name__)

@species.route('/species', methods=['POST'])
def add_species_route():
    return controllers.add_species()

@species.route('/species', methods=['GET'])
def get_all_species_route():
    return controllers.get_all_species()

@species.route('/species/<species_id>', methods=['GET'])
def get_species_by_id_route(species_id):
    return controllers.get_species_by_id(species_id)

@species.route('/species/<species_id>', methods=['PUT'])
def update_species_by_id_route(species_id):
    return controllers.update_species_by_id(species_id)

@species.route('/species/delete/<species_id>', methods=['DELETE'])
def delete_species_by_id_route(species_id):
    return controllers.delete_species_by_id(species_id)