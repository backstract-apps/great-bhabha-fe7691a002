from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


async def get_lists_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Lists)
    query = query.filter(and_(models.Lists.id == id))

    lists_one = query.first()

    lists_one = (
        (lists_one.to_dict() if hasattr(lists_one, "to_dict") else vars(lists_one))
        if lists_one
        else lists_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lists_one": lists_one},
    }
    return res


async def get_tasks(request: Request, db: Session):

    query = db.query(models.Tasks)

    tasks_all = query.all()
    tasks_all = (
        [new_data.to_dict() for new_data in tasks_all] if tasks_all else tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_all": tasks_all},
    }
    return res


async def put_lists_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutListsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    color_hex: str = raw_data.color_hex
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Lists)
    query = query.filter(and_(models.Lists.id == id))
    lists_edited_record = query.first()

    if lists_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "color_hex": color_hex,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(lists_edited_record, key, value)

        db.commit()

        # db.refresh(lists_edited_record)

        lists_edited_record = (
            lists_edited_record.to_dict()
            if hasattr(lists_edited_record, "to_dict")
            else vars(lists_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lists_edited_record": lists_edited_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    username: str = raw_data.username
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "username": username,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        # db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_lists(request: Request, db: Session):

    query = db.query(models.Lists)

    lists_all = query.all()
    lists_all = (
        [new_data.to_dict() for new_data in lists_all] if lists_all else lists_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lists_all": lists_all},
    }
    return res


async def post_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostTasks,
):
    list_id: Union[int, float] = raw_data.list_id
    title: str = raw_data.title
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    is_completed: Union[int, float] = raw_data.is_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "list_id": list_id,
        "due_date_dt": due_date_dt,
        "is_completed": is_completed,
        "created_at_dt": created_at_dt,
    }
    new_tasks = models.Tasks(**record_to_be_added)
    db.add(new_tasks)
    db.commit()
    # db.refresh(new_tasks)
    tasks_inserted_record = new_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_inserted_record": tasks_inserted_record},
    }
    return res


async def put_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTasksId,
):
    id: Union[int, float] = raw_data.id
    list_id: Union[int, float] = raw_data.list_id
    title: str = raw_data.title
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    is_completed: Union[int, float] = raw_data.is_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))
    tasks_edited_record = query.first()

    if tasks_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "list_id": list_id,
            "due_date_dt": due_date_dt,
            "is_completed": is_completed,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(tasks_edited_record, key, value)

        db.commit()

        # db.refresh(tasks_edited_record)

        tasks_edited_record = (
            tasks_edited_record.to_dict()
            if hasattr(tasks_edited_record, "to_dict")
            else vars(tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_edited_record": tasks_edited_record},
    }
    return res


async def get_users(request: Request, db: Session):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_tasks_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    tasks_one = query.first()

    tasks_one = (
        (tasks_one.to_dict() if hasattr(tasks_one, "to_dict") else vars(tasks_one))
        if tasks_one
        else tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_one": tasks_one},
    }
    return res


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_lists(
    request: Request,
    db: Session,
    raw_data: schemas.PostLists,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    color_hex: str = raw_data.color_hex
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "color_hex": color_hex,
        "created_at_dt": created_at_dt,
    }
    new_lists = models.Lists(**record_to_be_added)
    db.add(new_lists)
    db.commit()
    # db.refresh(new_lists)
    lists_inserted_record = new_lists.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lists_inserted_record": lists_inserted_record},
    }
    return res


async def delete_tasks_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tasks_deleted = record_to_delete.to_dict()
    else:
        tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_deleted": tasks_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    username: str = raw_data.username
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "username": username,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    # db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def delete_lists_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Lists)
    query = query.filter(and_(models.Lists.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        lists_deleted = record_to_delete.to_dict()
    else:
        lists_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lists_deleted": lists_deleted},
    }
    return res
