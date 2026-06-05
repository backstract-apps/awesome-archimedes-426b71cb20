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

    secret_key = """m8Eqb9bvjMz7-w8e0gltKWYvGllY0cN1ajLpVn7Zjog="""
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

    secret_key = """m8Eqb9bvjMz7-w8e0gltKWYvGllY0cN1ajLpVn7Zjog="""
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


async def get_merchant_analytics_snapshots(
    request: Request,
    db: Session,
):

    query = db.query(models.MerchantAnalyticsSnapshots)

    merchant_analytics_snapshots_all = query.all()
    merchant_analytics_snapshots_all = (
        [new_data.to_dict() for new_data in merchant_analytics_snapshots_all]
        if merchant_analytics_snapshots_all
        else merchant_analytics_snapshots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"merchant_analytics_snapshots_all": merchant_analytics_snapshots_all},
    }
    return res


async def get_merchant_analytics_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MerchantAnalyticsSnapshots)
    query = query.filter(and_(models.MerchantAnalyticsSnapshots.id == id))

    merchant_analytics_snapshots_one = query.first()

    merchant_analytics_snapshots_one = (
        (
            merchant_analytics_snapshots_one.to_dict()
            if hasattr(merchant_analytics_snapshots_one, "to_dict")
            else vars(merchant_analytics_snapshots_one)
        )
        if merchant_analytics_snapshots_one
        else merchant_analytics_snapshots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"merchant_analytics_snapshots_one": merchant_analytics_snapshots_one},
    }
    return res


async def post_merchant_analytics_snapshots(
    request: Request,
    db: Session,
    raw_data: schemas.PostMerchantAnalyticsSnapshots,
):
    merchant_user_id: Union[int, float] = raw_data.merchant_user_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    total_revenue_cdf: float = raw_data.total_revenue_cdf
    total_revenue_usd: float = raw_data.total_revenue_usd
    transaction_count: Union[int, float] = raw_data.transaction_count
    unique_customers: Union[int, float] = raw_data.unique_customers
    peak_hour: Union[int, float] = raw_data.peak_hour
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "peak_hour": peak_hour,
        "created_at_dt": created_at_dt,
        "snapshot_date": snapshot_date,
        "merchant_user_id": merchant_user_id,
        "unique_customers": unique_customers,
        "total_revenue_cdf": total_revenue_cdf,
        "total_revenue_usd": total_revenue_usd,
        "transaction_count": transaction_count,
    }
    new_merchant_analytics_snapshots = models.MerchantAnalyticsSnapshots(
        **record_to_be_added
    )
    db.add(new_merchant_analytics_snapshots)
    db.commit()
    db.refresh(new_merchant_analytics_snapshots)
    merchant_analytics_snapshots_inserted_record = (
        new_merchant_analytics_snapshots.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "merchant_analytics_snapshots_inserted_record": merchant_analytics_snapshots_inserted_record
        },
    }
    return res


async def put_merchant_analytics_snapshots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMerchantAnalyticsSnapshotsId,
):
    id: str = raw_data.id
    merchant_user_id: Union[int, float] = raw_data.merchant_user_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    total_revenue_cdf: float = raw_data.total_revenue_cdf
    total_revenue_usd: float = raw_data.total_revenue_usd
    transaction_count: Union[int, float] = raw_data.transaction_count
    unique_customers: Union[int, float] = raw_data.unique_customers
    peak_hour: Union[int, float] = raw_data.peak_hour
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MerchantAnalyticsSnapshots)
    query = query.filter(and_(models.MerchantAnalyticsSnapshots.id == id))
    merchant_analytics_snapshots_edited_record = query.first()

    if merchant_analytics_snapshots_edited_record:
        for key, value in {
            "id": id,
            "peak_hour": peak_hour,
            "created_at_dt": created_at_dt,
            "snapshot_date": snapshot_date,
            "merchant_user_id": merchant_user_id,
            "unique_customers": unique_customers,
            "total_revenue_cdf": total_revenue_cdf,
            "total_revenue_usd": total_revenue_usd,
            "transaction_count": transaction_count,
        }.items():
            setattr(merchant_analytics_snapshots_edited_record, key, value)

        db.commit()

        db.refresh(merchant_analytics_snapshots_edited_record)

        merchant_analytics_snapshots_edited_record = (
            merchant_analytics_snapshots_edited_record.to_dict()
            if hasattr(merchant_analytics_snapshots_edited_record, "to_dict")
            else vars(merchant_analytics_snapshots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "merchant_analytics_snapshots_edited_record": merchant_analytics_snapshots_edited_record
        },
    }
    return res


async def delete_merchant_analytics_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MerchantAnalyticsSnapshots)
    query = query.filter(and_(models.MerchantAnalyticsSnapshots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        merchant_analytics_snapshots_deleted = record_to_delete.to_dict()
    else:
        merchant_analytics_snapshots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "merchant_analytics_snapshots_deleted": merchant_analytics_snapshots_deleted
        },
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_kyc_documents(
    request: Request,
    db: Session,
):

    query = db.query(models.KycDocuments)

    kyc_documents_all = query.all()
    kyc_documents_all = (
        [new_data.to_dict() for new_data in kyc_documents_all]
        if kyc_documents_all
        else kyc_documents_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"kyc_documents_all": kyc_documents_all},
    }
    return res


async def get_kyc_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.KycDocuments)
    query = query.filter(and_(models.KycDocuments.id == id))

    kyc_documents_one = query.first()

    kyc_documents_one = (
        (
            kyc_documents_one.to_dict()
            if hasattr(kyc_documents_one, "to_dict")
            else vars(kyc_documents_one)
        )
        if kyc_documents_one
        else kyc_documents_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"kyc_documents_one": kyc_documents_one},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    preferred_language: str = raw_data.preferred_language
    kyc_tier: Union[int, float] = raw_data.kyc_tier
    phone_number: str = raw_data.phone_number
    account_type: str = raw_data.account_type
    pin_hash: str = raw_data.pin_hash
    biometric_enabled: Union[int, float] = raw_data.biometric_enabled
    avatar_url: str = raw_data.avatar_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "kyc_tier": kyc_tier,
        "pin_hash": pin_hash,
        "full_name": full_name,
        "avatar_url": avatar_url,
        "account_type": account_type,
        "phone_number": phone_number,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "biometric_enabled": biometric_enabled,
        "preferred_language": preferred_language,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    preferred_language: str = raw_data.preferred_language
    kyc_tier: Union[int, float] = raw_data.kyc_tier
    phone_number: str = raw_data.phone_number
    account_type: str = raw_data.account_type
    pin_hash: str = raw_data.pin_hash
    biometric_enabled: Union[int, float] = raw_data.biometric_enabled
    avatar_url: str = raw_data.avatar_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "kyc_tier": kyc_tier,
            "pin_hash": pin_hash,
            "full_name": full_name,
            "avatar_url": avatar_url,
            "account_type": account_type,
            "phone_number": phone_number,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "biometric_enabled": biometric_enabled,
            "preferred_language": preferred_language,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJwZXllbGluZ2EubWFuZ2FuYUBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJjOTI4NGUxZTEwNjc0N2ZmYjFlMGQ1MDVmOTVhMDJhNiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJQYXRyaWNrUGV5ZWxpbmdhIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxMjE5MzU4LCAiZXhwaXJ5X3RpbWUiOiAxNzgxMjE5MzU4ff0XoChhHz7NNSkFHsP3kRwYRTKk_c6sAMYKsh4-4hSKZswH6vuAt1r4T1dD0pUS0w1F-oVhci4BMFCMuJHJJA8",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_808b09cd935a475eabd16f2c72c6ea3f",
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


async def post_kyc_documents(
    request: Request,
    db: Session,
    raw_data: schemas.PostKycDocuments,
):
    user_id: Union[int, float] = raw_data.user_id
    document_type: str = raw_data.document_type
    document_url: str = raw_data.document_url
    verification_status: str = raw_data.verification_status
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)
    rejection_reason: str = raw_data.rejection_reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "document_url": document_url,
        "created_at_dt": created_at_dt,
        "document_type": document_type,
        "updated_at_dt": updated_at_dt,
        "reviewed_at_dt": reviewed_at_dt,
        "rejection_reason": rejection_reason,
        "verification_status": verification_status,
    }
    new_kyc_documents = models.KycDocuments(**record_to_be_added)
    db.add(new_kyc_documents)
    db.commit()
    db.refresh(new_kyc_documents)
    kyc_documents_inserted_record = new_kyc_documents.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"kyc_documents_inserted_record": kyc_documents_inserted_record},
    }
    return res


async def put_kyc_documents_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutKycDocumentsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    document_type: str = raw_data.document_type
    document_url: str = raw_data.document_url
    verification_status: str = raw_data.verification_status
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)
    rejection_reason: str = raw_data.rejection_reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.KycDocuments)
    query = query.filter(and_(models.KycDocuments.id == id))
    kyc_documents_edited_record = query.first()

    if kyc_documents_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "document_url": document_url,
            "created_at_dt": created_at_dt,
            "document_type": document_type,
            "updated_at_dt": updated_at_dt,
            "reviewed_at_dt": reviewed_at_dt,
            "rejection_reason": rejection_reason,
            "verification_status": verification_status,
        }.items():
            setattr(kyc_documents_edited_record, key, value)

        db.commit()

        db.refresh(kyc_documents_edited_record)

        kyc_documents_edited_record = (
            kyc_documents_edited_record.to_dict()
            if hasattr(kyc_documents_edited_record, "to_dict")
            else vars(kyc_documents_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"kyc_documents_edited_record": kyc_documents_edited_record},
    }
    return res


async def delete_kyc_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.KycDocuments)
    query = query.filter(and_(models.KycDocuments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        kyc_documents_deleted = record_to_delete.to_dict()
    else:
        kyc_documents_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"kyc_documents_deleted": kyc_documents_deleted},
    }
    return res


async def get_merchant_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.MerchantProfiles)

    merchant_profiles_all = query.all()
    merchant_profiles_all = (
        [new_data.to_dict() for new_data in merchant_profiles_all]
        if merchant_profiles_all
        else merchant_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"merchant_profiles_all": merchant_profiles_all},
    }
    return res


async def get_merchant_qr_codes(
    request: Request,
    db: Session,
):

    query = db.query(models.MerchantQrCodes)

    merchant_qr_codes_all = query.all()
    merchant_qr_codes_all = (
        [new_data.to_dict() for new_data in merchant_qr_codes_all]
        if merchant_qr_codes_all
        else merchant_qr_codes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"merchant_qr_codes_all": merchant_qr_codes_all},
    }
    return res


async def get_merchant_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MerchantProfiles)
    query = query.filter(and_(models.MerchantProfiles.id == id))

    merchant_profiles_one = query.first()

    merchant_profiles_one = (
        (
            merchant_profiles_one.to_dict()
            if hasattr(merchant_profiles_one, "to_dict")
            else vars(merchant_profiles_one)
        )
        if merchant_profiles_one
        else merchant_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"merchant_profiles_one": merchant_profiles_one},
    }
    return res


async def post_merchant_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostMerchantProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    merchant_display_name: str = raw_data.merchant_display_name
    logo_url: str = raw_data.logo_url
    business_category: str = raw_data.business_category
    market_location: str = raw_data.market_location
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "logo_url": logo_url,
        "is_verified": is_verified,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "market_location": market_location,
        "business_category": business_category,
        "merchant_display_name": merchant_display_name,
    }
    new_merchant_profiles = models.MerchantProfiles(**record_to_be_added)
    db.add(new_merchant_profiles)
    db.commit()
    db.refresh(new_merchant_profiles)
    merchant_profiles_inserted_record = new_merchant_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "merchant_profiles_inserted_record": merchant_profiles_inserted_record
        },
    }
    return res


async def put_merchant_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMerchantProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    merchant_display_name: str = raw_data.merchant_display_name
    logo_url: str = raw_data.logo_url
    business_category: str = raw_data.business_category
    market_location: str = raw_data.market_location
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.MerchantProfiles)
    query = query.filter(and_(models.MerchantProfiles.id == id))
    merchant_profiles_edited_record = query.first()

    if merchant_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "logo_url": logo_url,
            "is_verified": is_verified,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "market_location": market_location,
            "business_category": business_category,
            "merchant_display_name": merchant_display_name,
        }.items():
            setattr(merchant_profiles_edited_record, key, value)

        db.commit()

        db.refresh(merchant_profiles_edited_record)

        merchant_profiles_edited_record = (
            merchant_profiles_edited_record.to_dict()
            if hasattr(merchant_profiles_edited_record, "to_dict")
            else vars(merchant_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"merchant_profiles_edited_record": merchant_profiles_edited_record},
    }
    return res


async def delete_merchant_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MerchantProfiles)
    query = query.filter(and_(models.MerchantProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        merchant_profiles_deleted = record_to_delete.to_dict()
    else:
        merchant_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"merchant_profiles_deleted": merchant_profiles_deleted},
    }
    return res


async def get_merchant_qr_codes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MerchantQrCodes)
    query = query.filter(and_(models.MerchantQrCodes.id == id))

    merchant_qr_codes_one = query.first()

    merchant_qr_codes_one = (
        (
            merchant_qr_codes_one.to_dict()
            if hasattr(merchant_qr_codes_one, "to_dict")
            else vars(merchant_qr_codes_one)
        )
        if merchant_qr_codes_one
        else merchant_qr_codes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"merchant_qr_codes_one": merchant_qr_codes_one},
    }
    return res


async def post_merchant_qr_codes(
    request: Request,
    db: Session,
    raw_data: schemas.PostMerchantQrCodes,
):
    merchant_user_id: Union[int, float] = raw_data.merchant_user_id
    qr_type: str = raw_data.qr_type
    encoded_payload: str = raw_data.encoded_payload
    amount_cdf: float = raw_data.amount_cdf
    is_active: Union[int, float] = raw_data.is_active
    scan_count: Union[int, float] = raw_data.scan_count
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "qr_type": qr_type,
        "is_active": is_active,
        "amount_cdf": amount_cdf,
        "scan_count": scan_count,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
        "updated_at_dt": updated_at_dt,
        "encoded_payload": encoded_payload,
        "merchant_user_id": merchant_user_id,
    }
    new_merchant_qr_codes = models.MerchantQrCodes(**record_to_be_added)
    db.add(new_merchant_qr_codes)
    db.commit()
    db.refresh(new_merchant_qr_codes)
    merchant_qr_codes_inserted_record = new_merchant_qr_codes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "merchant_qr_codes_inserted_record": merchant_qr_codes_inserted_record
        },
    }
    return res


async def put_merchant_qr_codes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMerchantQrCodesId,
):
    id: str = raw_data.id
    merchant_user_id: Union[int, float] = raw_data.merchant_user_id
    qr_type: str = raw_data.qr_type
    encoded_payload: str = raw_data.encoded_payload
    amount_cdf: float = raw_data.amount_cdf
    is_active: Union[int, float] = raw_data.is_active
    scan_count: Union[int, float] = raw_data.scan_count
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.MerchantQrCodes)
    query = query.filter(and_(models.MerchantQrCodes.id == id))
    merchant_qr_codes_edited_record = query.first()

    if merchant_qr_codes_edited_record:
        for key, value in {
            "id": id,
            "qr_type": qr_type,
            "is_active": is_active,
            "amount_cdf": amount_cdf,
            "scan_count": scan_count,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
            "updated_at_dt": updated_at_dt,
            "encoded_payload": encoded_payload,
            "merchant_user_id": merchant_user_id,
        }.items():
            setattr(merchant_qr_codes_edited_record, key, value)

        db.commit()

        db.refresh(merchant_qr_codes_edited_record)

        merchant_qr_codes_edited_record = (
            merchant_qr_codes_edited_record.to_dict()
            if hasattr(merchant_qr_codes_edited_record, "to_dict")
            else vars(merchant_qr_codes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"merchant_qr_codes_edited_record": merchant_qr_codes_edited_record},
    }
    return res


async def delete_merchant_qr_codes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MerchantQrCodes)
    query = query.filter(and_(models.MerchantQrCodes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        merchant_qr_codes_deleted = record_to_delete.to_dict()
    else:
        merchant_qr_codes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"merchant_qr_codes_deleted": merchant_qr_codes_deleted},
    }
    return res


async def get_wallet_operator_links(
    request: Request,
    db: Session,
):

    query = db.query(models.WalletOperatorLinks)

    wallet_operator_links_all = query.all()
    wallet_operator_links_all = (
        [new_data.to_dict() for new_data in wallet_operator_links_all]
        if wallet_operator_links_all
        else wallet_operator_links_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wallet_operator_links_all": wallet_operator_links_all},
    }
    return res


async def get_transactions(
    request: Request,
    db: Session,
):

    query = db.query(models.Transactions)

    transactions_all = query.all()
    transactions_all = (
        [new_data.to_dict() for new_data in transactions_all]
        if transactions_all
        else transactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transactions_all": transactions_all},
    }
    return res


async def get_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Transactions)
    query = query.filter(and_(models.Transactions.id == id))

    transactions_one = query.first()

    transactions_one = (
        (
            transactions_one.to_dict()
            if hasattr(transactions_one, "to_dict")
            else vars(transactions_one)
        )
        if transactions_one
        else transactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transactions_one": transactions_one},
    }
    return res


async def get_audit_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.AuditLogs)

    audit_logs_all = query.all()
    audit_logs_all = (
        [new_data.to_dict() for new_data in audit_logs_all]
        if audit_logs_all
        else audit_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_all": audit_logs_all},
    }
    return res


async def get_wallet_operator_links_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WalletOperatorLinks)
    query = query.filter(and_(models.WalletOperatorLinks.id == id))

    wallet_operator_links_one = query.first()

    wallet_operator_links_one = (
        (
            wallet_operator_links_one.to_dict()
            if hasattr(wallet_operator_links_one, "to_dict")
            else vars(wallet_operator_links_one)
        )
        if wallet_operator_links_one
        else wallet_operator_links_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wallet_operator_links_one": wallet_operator_links_one},
    }
    return res


async def get_bill_payments(
    request: Request,
    db: Session,
):

    query = db.query(models.BillPayments)

    bill_payments_all = query.all()
    bill_payments_all = (
        [new_data.to_dict() for new_data in bill_payments_all]
        if bill_payments_all
        else bill_payments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bill_payments_all": bill_payments_all},
    }
    return res


async def get_bill_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BillPayments)
    query = query.filter(and_(models.BillPayments.id == id))

    bill_payments_one = query.first()

    bill_payments_one = (
        (
            bill_payments_one.to_dict()
            if hasattr(bill_payments_one, "to_dict")
            else vars(bill_payments_one)
        )
        if bill_payments_one
        else bill_payments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bill_payments_one": bill_payments_one},
    }
    return res


async def post_bill_payments(
    request: Request,
    db: Session,
    raw_data: schemas.PostBillPayments,
):
    transaction_id: Union[int, float] = raw_data.transaction_id
    service_provider: str = raw_data.service_provider
    service_type: str = raw_data.service_type
    account_reference: str = raw_data.account_reference
    amount_cdf: float = raw_data.amount_cdf
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "amount_cdf": amount_cdf,
        "service_type": service_type,
        "created_at_dt": created_at_dt,
        "transaction_id": transaction_id,
        "service_provider": service_provider,
        "account_reference": account_reference,
    }
    new_bill_payments = models.BillPayments(**record_to_be_added)
    db.add(new_bill_payments)
    db.commit()
    db.refresh(new_bill_payments)
    bill_payments_inserted_record = new_bill_payments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bill_payments_inserted_record": bill_payments_inserted_record},
    }
    return res


async def put_bill_payments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBillPaymentsId,
):
    id: str = raw_data.id
    transaction_id: Union[int, float] = raw_data.transaction_id
    service_provider: str = raw_data.service_provider
    service_type: str = raw_data.service_type
    account_reference: str = raw_data.account_reference
    amount_cdf: float = raw_data.amount_cdf
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BillPayments)
    query = query.filter(and_(models.BillPayments.id == id))
    bill_payments_edited_record = query.first()

    if bill_payments_edited_record:
        for key, value in {
            "id": id,
            "amount_cdf": amount_cdf,
            "service_type": service_type,
            "created_at_dt": created_at_dt,
            "transaction_id": transaction_id,
            "service_provider": service_provider,
            "account_reference": account_reference,
        }.items():
            setattr(bill_payments_edited_record, key, value)

        db.commit()

        db.refresh(bill_payments_edited_record)

        bill_payments_edited_record = (
            bill_payments_edited_record.to_dict()
            if hasattr(bill_payments_edited_record, "to_dict")
            else vars(bill_payments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bill_payments_edited_record": bill_payments_edited_record},
    }
    return res


async def delete_bill_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BillPayments)
    query = query.filter(and_(models.BillPayments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bill_payments_deleted = record_to_delete.to_dict()
    else:
        bill_payments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bill_payments_deleted": bill_payments_deleted},
    }
    return res


async def get_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    audit_logs_one = query.first()

    audit_logs_one = (
        (
            audit_logs_one.to_dict()
            if hasattr(audit_logs_one, "to_dict")
            else vars(audit_logs_one)
        )
        if audit_logs_one
        else audit_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_one": audit_logs_one},
    }
    return res


async def post_audit_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAuditLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    action: str = raw_data.action
    ip_address: str = raw_data.ip_address
    device_info: str = raw_data.device_info
    metadata: str = raw_data.metadata
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "action": action,
        "user_id": user_id,
        "metadata": metadata,
        "ip_address": ip_address,
        "device_info": device_info,
        "created_at_dt": created_at_dt,
    }
    new_audit_logs = models.AuditLogs(**record_to_be_added)
    db.add(new_audit_logs)
    db.commit()
    db.refresh(new_audit_logs)
    audit_logs_inserted_record = new_audit_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_inserted_record": audit_logs_inserted_record},
    }
    return res


async def put_audit_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAuditLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    action: str = raw_data.action
    ip_address: str = raw_data.ip_address
    device_info: str = raw_data.device_info
    metadata: str = raw_data.metadata
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))
    audit_logs_edited_record = query.first()

    if audit_logs_edited_record:
        for key, value in {
            "id": id,
            "action": action,
            "user_id": user_id,
            "metadata": metadata,
            "ip_address": ip_address,
            "device_info": device_info,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(audit_logs_edited_record, key, value)

        db.commit()

        db.refresh(audit_logs_edited_record)

        audit_logs_edited_record = (
            audit_logs_edited_record.to_dict()
            if hasattr(audit_logs_edited_record, "to_dict")
            else vars(audit_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_edited_record": audit_logs_edited_record},
    }
    return res


async def delete_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        audit_logs_deleted = record_to_delete.to_dict()
    else:
        audit_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_deleted": audit_logs_deleted},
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


async def post_transactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostTransactions,
):
    sender_wallet_id: Union[int, float] = raw_data.sender_wallet_id
    receiver_wallet_id: Union[int, float] = raw_data.receiver_wallet_id
    amount_cdf: float = raw_data.amount_cdf
    amount_usd: float = raw_data.amount_usd
    fee_cdf: float = raw_data.fee_cdf
    transaction_type: str = raw_data.transaction_type
    status: str = raw_data.status
    qr_code_id: Union[int, float] = raw_data.qr_code_id
    reference_code: str = raw_data.reference_code
    description: str = raw_data.description
    receipt_url: str = raw_data.receipt_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "fee_cdf": fee_cdf,
        "amount_cdf": amount_cdf,
        "amount_usd": amount_usd,
        "qr_code_id": qr_code_id,
        "description": description,
        "receipt_url": receipt_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "reference_code": reference_code,
        "sender_wallet_id": sender_wallet_id,
        "transaction_type": transaction_type,
        "receiver_wallet_id": receiver_wallet_id,
    }
    new_transactions = models.Transactions(**record_to_be_added)
    db.add(new_transactions)
    db.commit()
    db.refresh(new_transactions)
    transactions_inserted_record = new_transactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transactions_inserted_record": transactions_inserted_record},
    }
    return res


async def put_transactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTransactionsId,
):
    id: str = raw_data.id
    sender_wallet_id: Union[int, float] = raw_data.sender_wallet_id
    receiver_wallet_id: Union[int, float] = raw_data.receiver_wallet_id
    amount_cdf: float = raw_data.amount_cdf
    amount_usd: float = raw_data.amount_usd
    fee_cdf: float = raw_data.fee_cdf
    transaction_type: str = raw_data.transaction_type
    status: str = raw_data.status
    qr_code_id: Union[int, float] = raw_data.qr_code_id
    reference_code: str = raw_data.reference_code
    description: str = raw_data.description
    receipt_url: str = raw_data.receipt_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Transactions)
    query = query.filter(and_(models.Transactions.id == id))
    transactions_edited_record = query.first()

    if transactions_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "fee_cdf": fee_cdf,
            "amount_cdf": amount_cdf,
            "amount_usd": amount_usd,
            "qr_code_id": qr_code_id,
            "description": description,
            "receipt_url": receipt_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "reference_code": reference_code,
            "sender_wallet_id": sender_wallet_id,
            "transaction_type": transaction_type,
            "receiver_wallet_id": receiver_wallet_id,
        }.items():
            setattr(transactions_edited_record, key, value)

        db.commit()

        db.refresh(transactions_edited_record)

        transactions_edited_record = (
            transactions_edited_record.to_dict()
            if hasattr(transactions_edited_record, "to_dict")
            else vars(transactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transactions_edited_record": transactions_edited_record},
    }
    return res


async def delete_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Transactions)
    query = query.filter(and_(models.Transactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        transactions_deleted = record_to_delete.to_dict()
    else:
        transactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transactions_deleted": transactions_deleted},
    }
    return res


async def post_wallet_operator_links(
    request: Request,
    db: Session,
    raw_data: schemas.PostWalletOperatorLinks,
):
    wallet_id: Union[int, float] = raw_data.wallet_id
    operator_name: str = raw_data.operator_name
    operator_account_number: str = raw_data.operator_account_number
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "wallet_id": wallet_id,
        "created_at_dt": created_at_dt,
        "operator_name": operator_name,
        "operator_account_number": operator_account_number,
    }
    new_wallet_operator_links = models.WalletOperatorLinks(**record_to_be_added)
    db.add(new_wallet_operator_links)
    db.commit()
    db.refresh(new_wallet_operator_links)
    wallet_operator_links_inserted_record = new_wallet_operator_links.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "wallet_operator_links_inserted_record": wallet_operator_links_inserted_record
        },
    }
    return res


async def get_app_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.AppSettings)

    app_settings_all = query.all()
    app_settings_all = (
        [new_data.to_dict() for new_data in app_settings_all]
        if app_settings_all
        else app_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_all": app_settings_all},
    }
    return res


async def get_app_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppSettings)
    query = query.filter(and_(models.AppSettings.id == id))

    app_settings_one = query.first()

    app_settings_one = (
        (
            app_settings_one.to_dict()
            if hasattr(app_settings_one, "to_dict")
            else vars(app_settings_one)
        )
        if app_settings_one
        else app_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_one": app_settings_one},
    }
    return res


async def post_app_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostAppSettings,
):
    user_id: Union[int, float] = raw_data.user_id
    language: str = raw_data.language
    push_notifications_enabled: Union[int, float] = raw_data.push_notifications_enabled
    sms_notifications_enabled: Union[int, float] = raw_data.sms_notifications_enabled
    biometric_login_enabled: Union[int, float] = raw_data.biometric_login_enabled
    dark_mode_enabled: Union[int, float] = raw_data.dark_mode_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "language": language,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "dark_mode_enabled": dark_mode_enabled,
        "biometric_login_enabled": biometric_login_enabled,
        "sms_notifications_enabled": sms_notifications_enabled,
        "push_notifications_enabled": push_notifications_enabled,
    }
    new_app_settings = models.AppSettings(**record_to_be_added)
    db.add(new_app_settings)
    db.commit()
    db.refresh(new_app_settings)
    app_settings_inserted_record = new_app_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_inserted_record": app_settings_inserted_record},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def get_wallets(
    request: Request,
    db: Session,
):

    query = db.query(models.Wallets)

    wallets_all = query.all()
    wallets_all = (
        [new_data.to_dict() for new_data in wallets_all] if wallets_all else wallets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wallets_all": wallets_all},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    transaction_id: Union[int, float] = raw_data.transaction_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    language: str = raw_data.language
    is_read: Union[int, float] = raw_data.is_read
    delivery_channel: str = raw_data.delivery_channel
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "is_read": is_read,
        "user_id": user_id,
        "language": language,
        "created_at_dt": created_at_dt,
        "transaction_id": transaction_id,
        "delivery_channel": delivery_channel,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    transaction_id: Union[int, float] = raw_data.transaction_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    language: str = raw_data.language
    is_read: Union[int, float] = raw_data.is_read
    delivery_channel: str = raw_data.delivery_channel
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "is_read": is_read,
            "user_id": user_id,
            "language": language,
            "created_at_dt": created_at_dt,
            "transaction_id": transaction_id,
            "delivery_channel": delivery_channel,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def put_wallet_operator_links_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWalletOperatorLinksId,
):
    id: str = raw_data.id
    wallet_id: Union[int, float] = raw_data.wallet_id
    operator_name: str = raw_data.operator_name
    operator_account_number: str = raw_data.operator_account_number
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.WalletOperatorLinks)
    query = query.filter(and_(models.WalletOperatorLinks.id == id))
    wallet_operator_links_edited_record = query.first()

    if wallet_operator_links_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "wallet_id": wallet_id,
            "created_at_dt": created_at_dt,
            "operator_name": operator_name,
            "operator_account_number": operator_account_number,
        }.items():
            setattr(wallet_operator_links_edited_record, key, value)

        db.commit()

        db.refresh(wallet_operator_links_edited_record)

        wallet_operator_links_edited_record = (
            wallet_operator_links_edited_record.to_dict()
            if hasattr(wallet_operator_links_edited_record, "to_dict")
            else vars(wallet_operator_links_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "wallet_operator_links_edited_record": wallet_operator_links_edited_record
        },
    }
    return res


async def delete_wallet_operator_links_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WalletOperatorLinks)
    query = query.filter(and_(models.WalletOperatorLinks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        wallet_operator_links_deleted = record_to_delete.to_dict()
    else:
        wallet_operator_links_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wallet_operator_links_deleted": wallet_operator_links_deleted},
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
            """m8Eqb9bvjMz7-w8e0gltKWYvGllY0cN1ajLpVn7Zjog=""",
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


async def get_wallets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Wallets)
    query = query.filter(and_(models.Wallets.id == id))

    wallets_one = query.first()

    wallets_one = (
        (
            wallets_one.to_dict()
            if hasattr(wallets_one, "to_dict")
            else vars(wallets_one)
        )
        if wallets_one
        else wallets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wallets_one": wallets_one},
    }
    return res


async def post_wallets(
    request: Request,
    db: Session,
    raw_data: schemas.PostWallets,
):
    user_id: Union[int, float] = raw_data.user_id
    balance_cdf: float = raw_data.balance_cdf
    balance_usd: float = raw_data.balance_usd
    daily_limit_cdf: float = raw_data.daily_limit_cdf
    monthly_limit_cdf: float = raw_data.monthly_limit_cdf
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "balance_cdf": balance_cdf,
        "balance_usd": balance_usd,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "daily_limit_cdf": daily_limit_cdf,
        "monthly_limit_cdf": monthly_limit_cdf,
    }
    new_wallets = models.Wallets(**record_to_be_added)
    db.add(new_wallets)
    db.commit()
    db.refresh(new_wallets)
    wallets_inserted_record = new_wallets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wallets_inserted_record": wallets_inserted_record},
    }
    return res


async def put_wallets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWalletsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    balance_cdf: float = raw_data.balance_cdf
    balance_usd: float = raw_data.balance_usd
    daily_limit_cdf: float = raw_data.daily_limit_cdf
    monthly_limit_cdf: float = raw_data.monthly_limit_cdf
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Wallets)
    query = query.filter(and_(models.Wallets.id == id))
    wallets_edited_record = query.first()

    if wallets_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "balance_cdf": balance_cdf,
            "balance_usd": balance_usd,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "daily_limit_cdf": daily_limit_cdf,
            "monthly_limit_cdf": monthly_limit_cdf,
        }.items():
            setattr(wallets_edited_record, key, value)

        db.commit()

        db.refresh(wallets_edited_record)

        wallets_edited_record = (
            wallets_edited_record.to_dict()
            if hasattr(wallets_edited_record, "to_dict")
            else vars(wallets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wallets_edited_record": wallets_edited_record},
    }
    return res


async def delete_wallets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Wallets)
    query = query.filter(and_(models.Wallets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        wallets_deleted = record_to_delete.to_dict()
    else:
        wallets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wallets_deleted": wallets_deleted},
    }
    return res


async def put_app_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAppSettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    language: str = raw_data.language
    push_notifications_enabled: Union[int, float] = raw_data.push_notifications_enabled
    sms_notifications_enabled: Union[int, float] = raw_data.sms_notifications_enabled
    biometric_login_enabled: Union[int, float] = raw_data.biometric_login_enabled
    dark_mode_enabled: Union[int, float] = raw_data.dark_mode_enabled
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AppSettings)
    query = query.filter(and_(models.AppSettings.id == id))
    app_settings_edited_record = query.first()

    if app_settings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "language": language,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "dark_mode_enabled": dark_mode_enabled,
            "biometric_login_enabled": biometric_login_enabled,
            "sms_notifications_enabled": sms_notifications_enabled,
            "push_notifications_enabled": push_notifications_enabled,
        }.items():
            setattr(app_settings_edited_record, key, value)

        db.commit()

        db.refresh(app_settings_edited_record)

        app_settings_edited_record = (
            app_settings_edited_record.to_dict()
            if hasattr(app_settings_edited_record, "to_dict")
            else vars(app_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_edited_record": app_settings_edited_record},
    }
    return res


async def delete_app_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppSettings)
    query = query.filter(and_(models.AppSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        app_settings_deleted = record_to_delete.to_dict()
    else:
        app_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_deleted": app_settings_deleted},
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
