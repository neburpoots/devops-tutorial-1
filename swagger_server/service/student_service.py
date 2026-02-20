from __future__ import annotations

import os
from typing import Any, Dict, List, Tuple, Union

from pymongo import MongoClient, ReturnDocument
from pymongo.errors import PyMongoError


def _env(name: str, default: str) -> str:
    v = os.getenv(name)
    return v if v else default


MONGO_URI = _env("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = _env("MONGO_DB", "student_db")
MONGO_COLLECTION = _env("MONGO_COLLECTION", "students")

_client = MongoClient(MONGO_URI)
_db = _client[MONGO_DB]
_col = _db[MONGO_COLLECTION]
# ensure uniqueness on student_id
_col.create_index("student_id", unique=True)


def _to_dict(student_obj: Any) -> Dict[str, Any]:
    if hasattr(student_obj, "to_dict"):
        return student_obj.to_dict()
    if isinstance(student_obj, dict):
        return student_obj
    return dict(student_obj.__dict__)


def add(student_obj: Any) -> Union[int, Tuple[str, int]]:
    s = _to_dict(student_obj)

    if not s.get("first_name") or not s.get("last_name"):
        return "invalid input", 400

    s.setdefault("grade_records", [])

    try:
        # auto increment: find max student_id
        # (simple approach good enough for tutorial; race conditions are acceptable here)
        max_doc = _col.find_one(sort=[("student_id", -1)], projection={"student_id": 1})
        next_id = (max_doc["student_id"] + 1) if max_doc and "student_id" in max_doc else 1
        student_id = int(s.get("student_id") or next_id)
        s["student_id"] = student_id

        _col.insert_one(s)
        return student_id

    except PyMongoError:
        # duplicate key => already exists
        return "Already exists", 409


def list_all() -> List[Dict[str, Any]]:
    docs = list(_col.find({}, projection={"_id": 0}))
    return docs


def get(student_id: int) -> Union[Dict[str, Any], Tuple[str, int]]:
    try:
        sid = int(student_id)
    except Exception:
        return "Invalid ID", 400

    doc = _col.find_one({"student_id": sid}, projection={"_id": 0})
    if not doc:
        return "Not found", 404
    return doc


def update(student_id: int, student_obj: Any) -> Union[Dict[str, Any], Tuple[str, int]]:
    try:
        sid = int(student_id)
    except Exception:
        return "Invalid ID", 400

    s = _to_dict(student_obj)
    s["student_id"] = sid
    s.setdefault("grade_records", [])

    doc = _col.find_one_and_update(
        {"student_id": sid},
        {"$set": s},
        projection={"_id": 0},
        return_document=ReturnDocument.AFTER,
    )
    if not doc:
        return "Not found", 404
    return doc


def delete(student_id: int) -> Union[str, Tuple[str, int]]:
    try:
        sid = int(student_id)
    except Exception:
        return "Bad Request", 400

    res = _col.delete_one({"student_id": sid})
    if res.deleted_count == 0:
        return "Student with specified student_id cannot be found", 404
    return "deleted"