import connexion
import six

from swagger_server.models.student import Student  # noqa: E501
from swagger_server import util

from swagger_server.service.student_service import *


def add_student(body=None):
    if connexion.request.is_json:
        body = Student.from_dict(connexion.request.get_json())
        return add(body)
    return "error", 500


def delete_student(student_id):
    return delete(student_id)

def get_student_by_id(student_id):
    return get_student_by_id(student_id)

def list_students():  # noqa: E501
    """list students"""
    return list_all()

def update_student(student_id):
    return update(student_id)

def average_grade(student_id):
    return average_grade(student_id)