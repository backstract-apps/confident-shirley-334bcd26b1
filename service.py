from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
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


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJqYXllc2gxODk5MkBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICIwMDU3NDk3NmZkMGI0YzdkOTE1Mzc5OGVjYTJkYzhlYyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJKYXllc2hQYXRlbCIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4NDAxODg1NiwgImV4cGlyeV90aW1lIjogMTc4NDAxODg1Nn3OARzAfNh-Z7njD_OJSQt-jK0nUjIZve6hySF2bqi_DIrUCpB_Q_di1h9vKbNnpKyvslnffKc8mD1qp89JBY8I",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_e859784daaca43dda21b5a8178e7c1a9",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """iyrEZKk2XMHmxhDOWCSTI093qlL0w2ap9Qf0p6p4OXI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_hrm_payroll_records(
    request: Request,
    db: Session,
):

    query = db.query(models.HrmPayrollRecords)

    hrm_payroll_records_all = query.all()
    hrm_payroll_records_all = (
        [new_data.to_dict() for new_data in hrm_payroll_records_all]
        if hrm_payroll_records_all
        else hrm_payroll_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hrm_payroll_records_all": hrm_payroll_records_all},
    }
    return res


async def get_hrm_payroll_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HrmPayrollRecords)
    query = query.filter(and_(models.HrmPayrollRecords.id == id))

    hrm_payroll_records_one = query.first()

    hrm_payroll_records_one = (
        (
            hrm_payroll_records_one.to_dict()
            if hasattr(hrm_payroll_records_one, "to_dict")
            else vars(hrm_payroll_records_one)
        )
        if hrm_payroll_records_one
        else hrm_payroll_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hrm_payroll_records_one": hrm_payroll_records_one},
    }
    return res


async def post_hrm_payroll_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostHrmPayrollRecords,
):
    employee_id: Union[int, float] = raw_data.employee_id
    pay_period_start_dt: str = convert_to_datetime(raw_data.pay_period_start_dt)
    pay_period_end_dt: str = convert_to_datetime(raw_data.pay_period_end_dt)
    basic_salary: float = raw_data.basic_salary
    bonuses: float = raw_data.bonuses
    deductions: float = raw_data.deductions
    net_pay: float = raw_data.net_pay
    status: str = raw_data.status
    paid_at_dt: str = convert_to_datetime(raw_data.paid_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "bonuses": bonuses,
        "net_pay": net_pay,
        "deductions": deductions,
        "paid_at_dt": paid_at_dt,
        "employee_id": employee_id,
        "basic_salary": basic_salary,
        "created_at_dt": created_at_dt,
        "pay_period_end_dt": pay_period_end_dt,
        "pay_period_start_dt": pay_period_start_dt,
    }
    new_hrm_payroll_records = models.HrmPayrollRecords(**record_to_be_added)
    db.add(new_hrm_payroll_records)
    db.commit()
    db.refresh(new_hrm_payroll_records)
    hrm_payroll_records_inserted_record = new_hrm_payroll_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "hrm_payroll_records_inserted_record": hrm_payroll_records_inserted_record
        },
    }
    return res


async def put_hrm_payroll_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHrmPayrollRecordsId,
):
    id: str = raw_data.id
    employee_id: Union[int, float] = raw_data.employee_id
    pay_period_start_dt: str = convert_to_datetime(raw_data.pay_period_start_dt)
    pay_period_end_dt: str = convert_to_datetime(raw_data.pay_period_end_dt)
    basic_salary: float = raw_data.basic_salary
    bonuses: float = raw_data.bonuses
    deductions: float = raw_data.deductions
    net_pay: float = raw_data.net_pay
    status: str = raw_data.status
    paid_at_dt: str = convert_to_datetime(raw_data.paid_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.HrmPayrollRecords)
    query = query.filter(and_(models.HrmPayrollRecords.id == id))
    hrm_payroll_records_edited_record = query.first()

    if hrm_payroll_records_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "bonuses": bonuses,
            "net_pay": net_pay,
            "deductions": deductions,
            "paid_at_dt": paid_at_dt,
            "employee_id": employee_id,
            "basic_salary": basic_salary,
            "created_at_dt": created_at_dt,
            "pay_period_end_dt": pay_period_end_dt,
            "pay_period_start_dt": pay_period_start_dt,
        }.items():
            setattr(hrm_payroll_records_edited_record, key, value)

        db.commit()

        db.refresh(hrm_payroll_records_edited_record)

        hrm_payroll_records_edited_record = (
            hrm_payroll_records_edited_record.to_dict()
            if hasattr(hrm_payroll_records_edited_record, "to_dict")
            else vars(hrm_payroll_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "hrm_payroll_records_edited_record": hrm_payroll_records_edited_record
        },
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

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


async def get_tasks(
    request: Request,
    db: Session,
):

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


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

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


async def delete_hrm_payroll_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HrmPayrollRecords)
    query = query.filter(and_(models.HrmPayrollRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        hrm_payroll_records_deleted = record_to_delete.to_dict()
    else:
        hrm_payroll_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hrm_payroll_records_deleted": hrm_payroll_records_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """iyrEZKk2XMHmxhDOWCSTI093qlL0w2ap9Qf0p6p4OXI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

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


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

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


async def get_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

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


async def post_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostTasks,
):
    assigned_to_user_id: Union[int, float] = raw_data.assigned_to_user_id
    lead_id: Union[int, float] = raw_data.lead_id
    title: str = raw_data.title
    description: str = raw_data.description
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    is_completed: Union[int, float] = raw_data.is_completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "lead_id": lead_id,
        "description": description,
        "due_date_dt": due_date_dt,
        "is_completed": is_completed,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "completed_at_dt": completed_at_dt,
        "assigned_to_user_id": assigned_to_user_id,
    }
    new_tasks = models.Tasks(**record_to_be_added)
    db.add(new_tasks)
    db.commit()
    db.refresh(new_tasks)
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
    id: str = raw_data.id
    assigned_to_user_id: Union[int, float] = raw_data.assigned_to_user_id
    lead_id: Union[int, float] = raw_data.lead_id
    title: str = raw_data.title
    description: str = raw_data.description
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    is_completed: Union[int, float] = raw_data.is_completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))
    tasks_edited_record = query.first()

    if tasks_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "lead_id": lead_id,
            "description": description,
            "due_date_dt": due_date_dt,
            "is_completed": is_completed,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "completed_at_dt": completed_at_dt,
            "assigned_to_user_id": assigned_to_user_id,
        }.items():
            setattr(tasks_edited_record, key, value)

        db.commit()

        db.refresh(tasks_edited_record)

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


async def delete_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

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


async def get_leads(
    request: Request,
    db: Session,
):

    query = db.query(models.Leads)

    leads_all = query.all()
    leads_all = (
        [new_data.to_dict() for new_data in leads_all] if leads_all else leads_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leads_all": leads_all},
    }
    return res


async def get_leads_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Leads)
    query = query.filter(and_(models.Leads.id == id))

    leads_one = query.first()

    leads_one = (
        (leads_one.to_dict() if hasattr(leads_one, "to_dict") else vars(leads_one))
        if leads_one
        else leads_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leads_one": leads_one},
    }
    return res


async def post_leads(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeads,
):
    assigned_to_user_id: Union[int, float] = raw_data.assigned_to_user_id
    full_name: str = raw_data.full_name
    company_name: str = raw_data.company_name
    email: str = raw_data.email
    phone: str = raw_data.phone
    stage: str = raw_data.stage
    deal_value: float = raw_data.deal_value
    last_contacted_at_dt: str = convert_to_datetime(raw_data.last_contacted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "email": email,
        "phone": phone,
        "stage": stage,
        "full_name": full_name,
        "deal_value": deal_value,
        "company_name": company_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "assigned_to_user_id": assigned_to_user_id,
        "last_contacted_at_dt": last_contacted_at_dt,
    }
    new_leads = models.Leads(**record_to_be_added)
    db.add(new_leads)
    db.commit()
    db.refresh(new_leads)
    leads_inserted_record = new_leads.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leads_inserted_record": leads_inserted_record},
    }
    return res


async def put_leads_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeadsId,
):
    id: str = raw_data.id
    assigned_to_user_id: Union[int, float] = raw_data.assigned_to_user_id
    full_name: str = raw_data.full_name
    company_name: str = raw_data.company_name
    email: str = raw_data.email
    phone: str = raw_data.phone
    stage: str = raw_data.stage
    deal_value: float = raw_data.deal_value
    last_contacted_at_dt: str = convert_to_datetime(raw_data.last_contacted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Leads)
    query = query.filter(and_(models.Leads.id == id))
    leads_edited_record = query.first()

    if leads_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "phone": phone,
            "stage": stage,
            "full_name": full_name,
            "deal_value": deal_value,
            "company_name": company_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "assigned_to_user_id": assigned_to_user_id,
            "last_contacted_at_dt": last_contacted_at_dt,
        }.items():
            setattr(leads_edited_record, key, value)

        db.commit()

        db.refresh(leads_edited_record)

        leads_edited_record = (
            leads_edited_record.to_dict()
            if hasattr(leads_edited_record, "to_dict")
            else vars(leads_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leads_edited_record": leads_edited_record},
    }
    return res


async def delete_leads_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Leads)
    query = query.filter(and_(models.Leads.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leads_deleted = record_to_delete.to_dict()
    else:
        leads_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leads_deleted": leads_deleted},
    }
    return res


async def get_leave_requests(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaveRequests)

    leave_requests_all = query.all()
    leave_requests_all = (
        [new_data.to_dict() for new_data in leave_requests_all]
        if leave_requests_all
        else leave_requests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_all": leave_requests_all},
    }
    return res


async def get_leave_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))

    leave_requests_one = query.first()

    leave_requests_one = (
        (
            leave_requests_one.to_dict()
            if hasattr(leave_requests_one, "to_dict")
            else vars(leave_requests_one)
        )
        if leave_requests_one
        else leave_requests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_one": leave_requests_one},
    }
    return res


async def post_leave_requests(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaveRequests,
):
    employee_id: Union[int, float] = raw_data.employee_id
    leave_type: str = raw_data.leave_type
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    status: str = raw_data.status
    reason: str = raw_data.reason
    approved_by_user_id: Union[int, float] = raw_data.approved_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "reason": reason,
        "status": status,
        "leave_type": leave_type,
        "employee_id": employee_id,
        "end_date_dt": end_date_dt,
        "created_at_dt": created_at_dt,
        "start_date_dt": start_date_dt,
        "updated_at_dt": updated_at_dt,
        "approved_by_user_id": approved_by_user_id,
    }
    new_leave_requests = models.LeaveRequests(**record_to_be_added)
    db.add(new_leave_requests)
    db.commit()
    db.refresh(new_leave_requests)
    leave_requests_inserted_record = new_leave_requests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_inserted_record": leave_requests_inserted_record},
    }
    return res


async def get_employees(
    request: Request,
    db: Session,
):

    query = db.query(models.Employees)

    employees_all = query.all()
    employees_all = (
        [new_data.to_dict() for new_data in employees_all]
        if employees_all
        else employees_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_all": employees_all},
    }
    return res


async def get_hrm_departments(
    request: Request,
    db: Session,
):

    query = db.query(models.HrmDepartments)

    hrm_departments_all = query.all()
    hrm_departments_all = (
        [new_data.to_dict() for new_data in hrm_departments_all]
        if hrm_departments_all
        else hrm_departments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hrm_departments_all": hrm_departments_all},
    }
    return res


async def get_hrm_attendance_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.HrmAttendanceLogs)

    hrm_attendance_logs_all = query.all()
    hrm_attendance_logs_all = (
        [new_data.to_dict() for new_data in hrm_attendance_logs_all]
        if hrm_attendance_logs_all
        else hrm_attendance_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hrm_attendance_logs_all": hrm_attendance_logs_all},
    }
    return res


async def put_leave_requests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaveRequestsId,
):
    id: str = raw_data.id
    employee_id: Union[int, float] = raw_data.employee_id
    leave_type: str = raw_data.leave_type
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    status: str = raw_data.status
    reason: str = raw_data.reason
    approved_by_user_id: Union[int, float] = raw_data.approved_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))
    leave_requests_edited_record = query.first()

    if leave_requests_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "status": status,
            "leave_type": leave_type,
            "employee_id": employee_id,
            "end_date_dt": end_date_dt,
            "created_at_dt": created_at_dt,
            "start_date_dt": start_date_dt,
            "updated_at_dt": updated_at_dt,
            "approved_by_user_id": approved_by_user_id,
        }.items():
            setattr(leave_requests_edited_record, key, value)

        db.commit()

        db.refresh(leave_requests_edited_record)

        leave_requests_edited_record = (
            leave_requests_edited_record.to_dict()
            if hasattr(leave_requests_edited_record, "to_dict")
            else vars(leave_requests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_edited_record": leave_requests_edited_record},
    }
    return res


async def get_crm_activities(
    request: Request,
    db: Session,
):

    query = db.query(models.CrmActivities)

    crm_activities_all = query.all()
    crm_activities_all = (
        [new_data.to_dict() for new_data in crm_activities_all]
        if crm_activities_all
        else crm_activities_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_activities_all": crm_activities_all},
    }
    return res


async def delete_leave_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leave_requests_deleted = record_to_delete.to_dict()
    else:
        leave_requests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_deleted": leave_requests_deleted},
    }
    return res


async def get_crm_activities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CrmActivities)
    query = query.filter(and_(models.CrmActivities.id == id))

    crm_activities_one = query.first()

    crm_activities_one = (
        (
            crm_activities_one.to_dict()
            if hasattr(crm_activities_one, "to_dict")
            else vars(crm_activities_one)
        )
        if crm_activities_one
        else crm_activities_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_activities_one": crm_activities_one},
    }
    return res


async def post_crm_activities(
    request: Request,
    db: Session,
    raw_data: schemas.PostCrmActivities,
):
    lead_id: Union[int, float] = raw_data.lead_id
    performed_by_user_id: Union[int, float] = raw_data.performed_by_user_id
    activity_type: str = raw_data.activity_type
    notes: str = raw_data.notes
    activity_date_dt: str = convert_to_datetime(raw_data.activity_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "lead_id": lead_id,
        "activity_type": activity_type,
        "created_at_dt": created_at_dt,
        "activity_date_dt": activity_date_dt,
        "performed_by_user_id": performed_by_user_id,
    }
    new_crm_activities = models.CrmActivities(**record_to_be_added)
    db.add(new_crm_activities)
    db.commit()
    db.refresh(new_crm_activities)
    crm_activities_inserted_record = new_crm_activities.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_activities_inserted_record": crm_activities_inserted_record},
    }
    return res


async def get_hrm_departments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HrmDepartments)
    query = query.filter(and_(models.HrmDepartments.id == id))

    hrm_departments_one = query.first()

    hrm_departments_one = (
        (
            hrm_departments_one.to_dict()
            if hasattr(hrm_departments_one, "to_dict")
            else vars(hrm_departments_one)
        )
        if hrm_departments_one
        else hrm_departments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hrm_departments_one": hrm_departments_one},
    }
    return res


async def post_hrm_departments(
    request: Request,
    db: Session,
    raw_data: schemas.PostHrmDepartments,
):
    name: str = raw_data.name
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_hrm_departments = models.HrmDepartments(**record_to_be_added)
    db.add(new_hrm_departments)
    db.commit()
    db.refresh(new_hrm_departments)
    hrm_departments_inserted_record = new_hrm_departments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hrm_departments_inserted_record": hrm_departments_inserted_record},
    }
    return res


async def put_hrm_departments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHrmDepartmentsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.HrmDepartments)
    query = query.filter(and_(models.HrmDepartments.id == id))
    hrm_departments_edited_record = query.first()

    if hrm_departments_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(hrm_departments_edited_record, key, value)

        db.commit()

        db.refresh(hrm_departments_edited_record)

        hrm_departments_edited_record = (
            hrm_departments_edited_record.to_dict()
            if hasattr(hrm_departments_edited_record, "to_dict")
            else vars(hrm_departments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hrm_departments_edited_record": hrm_departments_edited_record},
    }
    return res


async def delete_hrm_departments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HrmDepartments)
    query = query.filter(and_(models.HrmDepartments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        hrm_departments_deleted = record_to_delete.to_dict()
    else:
        hrm_departments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hrm_departments_deleted": hrm_departments_deleted},
    }
    return res


async def get_employees_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Employees)
    query = query.filter(and_(models.Employees.id == id))

    employees_one = query.first()

    employees_one = (
        (
            employees_one.to_dict()
            if hasattr(employees_one, "to_dict")
            else vars(employees_one)
        )
        if employees_one
        else employees_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_one": employees_one},
    }
    return res


async def post_employees(
    request: Request,
    db: Session,
    raw_data: schemas.PostEmployees,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    department_id: Union[int, float] = raw_data.department_id
    job_title: str = raw_data.job_title
    salary: float = raw_data.salary
    manager_id: Union[int, float] = raw_data.manager_id
    date_of_joining_dt: str = convert_to_datetime(raw_data.date_of_joining_dt)
    status: str = raw_data.status
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "role": role,
        "salary": salary,
        "status": status,
        "user_id": user_id,
        "full_name": full_name,
        "job_title": job_title,
        "manager_id": manager_id,
        "created_at_dt": created_at_dt,
        "department_id": department_id,
        "updated_at_dt": updated_at_dt,
        "date_of_joining_dt": date_of_joining_dt,
    }
    new_employees = models.Employees(**record_to_be_added)
    db.add(new_employees)
    db.commit()
    db.refresh(new_employees)
    employees_inserted_record = new_employees.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_inserted_record": employees_inserted_record},
    }
    return res


async def put_employees_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEmployeesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    department_id: Union[int, float] = raw_data.department_id
    job_title: str = raw_data.job_title
    salary: float = raw_data.salary
    manager_id: Union[int, float] = raw_data.manager_id
    date_of_joining_dt: str = convert_to_datetime(raw_data.date_of_joining_dt)
    status: str = raw_data.status
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Employees)
    query = query.filter(and_(models.Employees.id == id))
    employees_edited_record = query.first()

    if employees_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "salary": salary,
            "status": status,
            "user_id": user_id,
            "full_name": full_name,
            "job_title": job_title,
            "manager_id": manager_id,
            "created_at_dt": created_at_dt,
            "department_id": department_id,
            "updated_at_dt": updated_at_dt,
            "date_of_joining_dt": date_of_joining_dt,
        }.items():
            setattr(employees_edited_record, key, value)

        db.commit()

        db.refresh(employees_edited_record)

        employees_edited_record = (
            employees_edited_record.to_dict()
            if hasattr(employees_edited_record, "to_dict")
            else vars(employees_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_edited_record": employees_edited_record},
    }
    return res


async def delete_employees_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Employees)
    query = query.filter(and_(models.Employees.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        employees_deleted = record_to_delete.to_dict()
    else:
        employees_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_deleted": employees_deleted},
    }
    return res


async def get_hrm_attendance_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HrmAttendanceLogs)
    query = query.filter(and_(models.HrmAttendanceLogs.id == id))

    hrm_attendance_logs_one = query.first()

    hrm_attendance_logs_one = (
        (
            hrm_attendance_logs_one.to_dict()
            if hasattr(hrm_attendance_logs_one, "to_dict")
            else vars(hrm_attendance_logs_one)
        )
        if hrm_attendance_logs_one
        else hrm_attendance_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hrm_attendance_logs_one": hrm_attendance_logs_one},
    }
    return res


async def post_hrm_attendance_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostHrmAttendanceLogs,
):
    employee_id: Union[int, float] = raw_data.employee_id
    clock_in_at_dt: str = convert_to_datetime(raw_data.clock_in_at_dt)
    clock_out_at_dt: str = convert_to_datetime(raw_data.clock_out_at_dt)
    work_hours: float = raw_data.work_hours
    note: str = raw_data.note
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "note": note,
        "work_hours": work_hours,
        "employee_id": employee_id,
        "created_at_dt": created_at_dt,
        "clock_in_at_dt": clock_in_at_dt,
        "clock_out_at_dt": clock_out_at_dt,
    }
    new_hrm_attendance_logs = models.HrmAttendanceLogs(**record_to_be_added)
    db.add(new_hrm_attendance_logs)
    db.commit()
    db.refresh(new_hrm_attendance_logs)
    hrm_attendance_logs_inserted_record = new_hrm_attendance_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "hrm_attendance_logs_inserted_record": hrm_attendance_logs_inserted_record
        },
    }
    return res


async def put_hrm_attendance_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHrmAttendanceLogsId,
):
    id: str = raw_data.id
    employee_id: Union[int, float] = raw_data.employee_id
    clock_in_at_dt: str = convert_to_datetime(raw_data.clock_in_at_dt)
    clock_out_at_dt: str = convert_to_datetime(raw_data.clock_out_at_dt)
    work_hours: float = raw_data.work_hours
    note: str = raw_data.note
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.HrmAttendanceLogs)
    query = query.filter(and_(models.HrmAttendanceLogs.id == id))
    hrm_attendance_logs_edited_record = query.first()

    if hrm_attendance_logs_edited_record:
        for key, value in {
            "id": id,
            "note": note,
            "work_hours": work_hours,
            "employee_id": employee_id,
            "created_at_dt": created_at_dt,
            "clock_in_at_dt": clock_in_at_dt,
            "clock_out_at_dt": clock_out_at_dt,
        }.items():
            setattr(hrm_attendance_logs_edited_record, key, value)

        db.commit()

        db.refresh(hrm_attendance_logs_edited_record)

        hrm_attendance_logs_edited_record = (
            hrm_attendance_logs_edited_record.to_dict()
            if hasattr(hrm_attendance_logs_edited_record, "to_dict")
            else vars(hrm_attendance_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "hrm_attendance_logs_edited_record": hrm_attendance_logs_edited_record
        },
    }
    return res


async def delete_hrm_attendance_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HrmAttendanceLogs)
    query = query.filter(and_(models.HrmAttendanceLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        hrm_attendance_logs_deleted = record_to_delete.to_dict()
    else:
        hrm_attendance_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hrm_attendance_logs_deleted": hrm_attendance_logs_deleted},
    }
    return res


async def put_crm_activities_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCrmActivitiesId,
):
    id: str = raw_data.id
    lead_id: Union[int, float] = raw_data.lead_id
    performed_by_user_id: Union[int, float] = raw_data.performed_by_user_id
    activity_type: str = raw_data.activity_type
    notes: str = raw_data.notes
    activity_date_dt: str = convert_to_datetime(raw_data.activity_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CrmActivities)
    query = query.filter(and_(models.CrmActivities.id == id))
    crm_activities_edited_record = query.first()

    if crm_activities_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "lead_id": lead_id,
            "activity_type": activity_type,
            "created_at_dt": created_at_dt,
            "activity_date_dt": activity_date_dt,
            "performed_by_user_id": performed_by_user_id,
        }.items():
            setattr(crm_activities_edited_record, key, value)

        db.commit()

        db.refresh(crm_activities_edited_record)

        crm_activities_edited_record = (
            crm_activities_edited_record.to_dict()
            if hasattr(crm_activities_edited_record, "to_dict")
            else vars(crm_activities_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_activities_edited_record": crm_activities_edited_record},
    }
    return res


async def delete_crm_activities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CrmActivities)
    query = query.filter(and_(models.CrmActivities.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        crm_activities_deleted = record_to_delete.to_dict()
    else:
        crm_activities_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"crm_activities_deleted": crm_activities_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """iyrEZKk2XMHmxhDOWCSTI093qlL0w2ap9Qf0p6p4OXI=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
