from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AppSettings(BaseModel):
    user_id: int
    language: str
    push_notifications_enabled: int
    sms_notifications_enabled: int
    biometric_login_enabled: int
    dark_mode_enabled: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAppSettings(BaseModel):
    user_id: int
    language: str
    push_notifications_enabled: int
    sms_notifications_enabled: int
    biometric_login_enabled: int
    dark_mode_enabled: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AuditLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    action: str
    ip_address: Optional[str]=None
    device_info: Optional[str]=None
    metadata: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadAuditLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    action: str
    ip_address: Optional[str]=None
    device_info: Optional[str]=None
    metadata: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BillPayments(BaseModel):
    transaction_id: int
    service_provider: str
    service_type: str
    account_reference: str
    amount_cdf: float
    created_at_dt: Optional[Any]=None


class ReadBillPayments(BaseModel):
    transaction_id: int
    service_provider: str
    service_type: str
    account_reference: str
    amount_cdf: float
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class KycDocuments(BaseModel):
    user_id: int
    document_type: str
    document_url: str
    verification_status: str
    reviewed_at_dt: Optional[Any]=None
    rejection_reason: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadKycDocuments(BaseModel):
    user_id: int
    document_type: str
    document_url: str
    verification_status: str
    reviewed_at_dt: Optional[Any]=None
    rejection_reason: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MerchantAnalyticsSnapshots(BaseModel):
    merchant_user_id: int
    snapshot_date: str
    total_revenue_cdf: float
    total_revenue_usd: float
    transaction_count: int
    unique_customers: int
    peak_hour: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadMerchantAnalyticsSnapshots(BaseModel):
    merchant_user_id: int
    snapshot_date: str
    total_revenue_cdf: float
    total_revenue_usd: float
    transaction_count: int
    unique_customers: int
    peak_hour: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MerchantProfiles(BaseModel):
    user_id: int
    merchant_display_name: str
    logo_url: Optional[str]=None
    business_category: Optional[str]=None
    market_location: Optional[str]=None
    is_verified: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMerchantProfiles(BaseModel):
    user_id: int
    merchant_display_name: str
    logo_url: Optional[str]=None
    business_category: Optional[str]=None
    market_location: Optional[str]=None
    is_verified: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MerchantQrCodes(BaseModel):
    merchant_user_id: int
    qr_type: str
    encoded_payload: str
    amount_cdf: Optional[float]=None
    is_active: int
    scan_count: int
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMerchantQrCodes(BaseModel):
    merchant_user_id: int
    qr_type: str
    encoded_payload: str
    amount_cdf: Optional[float]=None
    is_active: int
    scan_count: int
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    transaction_id: Optional[Union[int, float]]=None
    notification_type: str
    title: str
    body: str
    language: str
    is_read: int
    delivery_channel: str
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    transaction_id: Optional[Union[int, float]]=None
    notification_type: str
    title: str
    body: str
    language: str
    is_read: int
    delivery_channel: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    full_name: str
    preferred_language: str
    kyc_tier: int
    phone_number: Optional[str]=None
    account_type: str
    pin_hash: Optional[str]=None
    biometric_enabled: int
    avatar_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    full_name: str
    preferred_language: str
    kyc_tier: int
    phone_number: Optional[str]=None
    account_type: str
    pin_hash: Optional[str]=None
    biometric_enabled: int
    avatar_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Transactions(BaseModel):
    sender_wallet_id: Optional[Union[int, float]]=None
    receiver_wallet_id: Optional[Union[int, float]]=None
    amount_cdf: float
    amount_usd: Optional[float]=None
    fee_cdf: float
    transaction_type: str
    status: str
    qr_code_id: Optional[Union[int, float]]=None
    reference_code: Optional[str]=None
    description: Optional[str]=None
    receipt_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTransactions(BaseModel):
    sender_wallet_id: Optional[Union[int, float]]=None
    receiver_wallet_id: Optional[Union[int, float]]=None
    amount_cdf: float
    amount_usd: Optional[float]=None
    fee_cdf: float
    transaction_type: str
    status: str
    qr_code_id: Optional[Union[int, float]]=None
    reference_code: Optional[str]=None
    description: Optional[str]=None
    receipt_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WalletOperatorLinks(BaseModel):
    wallet_id: int
    operator_name: str
    operator_account_number: str
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadWalletOperatorLinks(BaseModel):
    wallet_id: int
    operator_name: str
    operator_account_number: str
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Wallets(BaseModel):
    user_id: int
    balance_cdf: float
    balance_usd: float
    daily_limit_cdf: float
    monthly_limit_cdf: float
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadWallets(BaseModel):
    user_id: int
    balance_cdf: float
    balance_usd: float
    daily_limit_cdf: float
    monthly_limit_cdf: float
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostMerchantAnalyticsSnapshots(BaseModel):
    merchant_user_id: int = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    total_revenue_cdf: Any = Field(...)
    total_revenue_usd: Any = Field(...)
    transaction_count: int = Field(...)
    unique_customers: int = Field(...)
    peak_hour: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMerchantAnalyticsSnapshotsId(BaseModel):
    id: str = Field(..., max_length=100)
    merchant_user_id: int = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    total_revenue_cdf: Any = Field(...)
    total_revenue_usd: Any = Field(...)
    transaction_count: int = Field(...)
    unique_customers: int = Field(...)
    peak_hour: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=100)
    preferred_language: str = Field(..., max_length=10)
    kyc_tier: Union[int, float] = Field(...)
    phone_number: Optional[str]=None
    account_type: str = Field(..., max_length=20)
    pin_hash: Optional[str]=None
    biometric_enabled: Union[int, float] = Field(...)
    avatar_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=100)
    preferred_language: str = Field(..., max_length=10)
    kyc_tier: Union[int, float] = Field(...)
    phone_number: Optional[str]=None
    account_type: str = Field(..., max_length=20)
    pin_hash: Optional[str]=None
    biometric_enabled: Union[int, float] = Field(...)
    avatar_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostKycDocuments(BaseModel):
    user_id: Union[int, float] = Field(...)
    document_type: str = Field(..., max_length=50)
    document_url: str = Field(..., max_length=500)
    verification_status: str = Field(..., max_length=20)
    reviewed_at_dt: Optional[str]=None
    rejection_reason: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutKycDocumentsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    document_type: str = Field(..., max_length=50)
    document_url: str = Field(..., max_length=500)
    verification_status: str = Field(..., max_length=20)
    reviewed_at_dt: Optional[str]=None
    rejection_reason: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMerchantProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    merchant_display_name: str = Field(..., max_length=150)
    logo_url: Optional[str]=None
    business_category: Optional[str]=None
    market_location: Optional[str]=None
    is_verified: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMerchantProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    merchant_display_name: str = Field(..., max_length=150)
    logo_url: Optional[str]=None
    business_category: Optional[str]=None
    market_location: Optional[str]=None
    is_verified: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMerchantQrCodes(BaseModel):
    merchant_user_id: Union[int, float] = Field(...)
    qr_type: str = Field(..., max_length=10)
    encoded_payload: str = Field(..., max_length=100)
    amount_cdf: Optional[Any]=None
    is_active: Union[int, float] = Field(...)
    scan_count: Union[int, float] = Field(...)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMerchantQrCodesId(BaseModel):
    id: str = Field(..., max_length=100)
    merchant_user_id: Union[int, float] = Field(...)
    qr_type: str = Field(..., max_length=10)
    encoded_payload: str = Field(..., max_length=100)
    amount_cdf: Optional[Any]=None
    is_active: Union[int, float] = Field(...)
    scan_count: Union[int, float] = Field(...)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBillPayments(BaseModel):
    transaction_id: Union[int, float] = Field(...)
    service_provider: str = Field(..., max_length=100)
    service_type: str = Field(..., max_length=50)
    account_reference: str = Field(..., max_length=100)
    amount_cdf: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBillPaymentsId(BaseModel):
    id: str = Field(..., max_length=100)
    transaction_id: Union[int, float] = Field(...)
    service_provider: str = Field(..., max_length=100)
    service_type: str = Field(..., max_length=50)
    account_reference: str = Field(..., max_length=100)
    amount_cdf: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAuditLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    action: str = Field(..., max_length=100)
    ip_address: Optional[str]=None
    device_info: Optional[str]=None
    metadata: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAuditLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    action: str = Field(..., max_length=100)
    ip_address: Optional[str]=None
    device_info: Optional[str]=None
    metadata: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTransactions(BaseModel):
    sender_wallet_id: Optional[Union[int, float]]=None
    receiver_wallet_id: Optional[Union[int, float]]=None
    amount_cdf: Any = Field(...)
    amount_usd: Optional[Any]=None
    fee_cdf: Any = Field(...)
    transaction_type: str = Field(..., max_length=30)
    status: str = Field(..., max_length=20)
    qr_code_id: Optional[Union[int, float]]=None
    reference_code: Optional[str]=None
    description: Optional[str]=None
    receipt_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTransactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    sender_wallet_id: Optional[Union[int, float]]=None
    receiver_wallet_id: Optional[Union[int, float]]=None
    amount_cdf: Any = Field(...)
    amount_usd: Optional[Any]=None
    fee_cdf: Any = Field(...)
    transaction_type: str = Field(..., max_length=30)
    status: str = Field(..., max_length=20)
    qr_code_id: Optional[Union[int, float]]=None
    reference_code: Optional[str]=None
    description: Optional[str]=None
    receipt_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWalletOperatorLinks(BaseModel):
    wallet_id: Union[int, float] = Field(...)
    operator_name: str = Field(..., max_length=50)
    operator_account_number: str = Field(..., max_length=50)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAppSettings(BaseModel):
    user_id: Union[int, float] = Field(...)
    language: str = Field(..., max_length=10)
    push_notifications_enabled: Union[int, float] = Field(...)
    sms_notifications_enabled: Union[int, float] = Field(...)
    biometric_login_enabled: Union[int, float] = Field(...)
    dark_mode_enabled: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    transaction_id: Optional[Union[int, float]]=None
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    language: str = Field(..., max_length=10)
    is_read: Union[int, float] = Field(...)
    delivery_channel: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    transaction_id: Optional[Union[int, float]]=None
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    language: str = Field(..., max_length=10)
    is_read: Union[int, float] = Field(...)
    delivery_channel: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWalletOperatorLinksId(BaseModel):
    id: str = Field(..., max_length=100)
    wallet_id: Union[int, float] = Field(...)
    operator_name: str = Field(..., max_length=50)
    operator_account_number: str = Field(..., max_length=50)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWallets(BaseModel):
    user_id: Union[int, float] = Field(...)
    balance_cdf: Any = Field(...)
    balance_usd: Any = Field(...)
    daily_limit_cdf: Any = Field(...)
    monthly_limit_cdf: Any = Field(...)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWalletsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    balance_cdf: Any = Field(...)
    balance_usd: Any = Field(...)
    daily_limit_cdf: Any = Field(...)
    monthly_limit_cdf: Any = Field(...)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAppSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    language: str = Field(..., max_length=10)
    push_notifications_enabled: Union[int, float] = Field(...)
    sms_notifications_enabled: Union[int, float] = Field(...)
    biometric_login_enabled: Union[int, float] = Field(...)
    dark_mode_enabled: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetMerchantAnalyticsSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for get_merchant_analytics_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMerchantAnalyticsSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_merchant_analytics_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetKycDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for get_kyc_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteKycDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_kyc_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMerchantProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_merchant_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMerchantProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_merchant_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMerchantQrCodesIdQueryParams(BaseModel):
    """Query parameter validation for get_merchant_qr_codes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMerchantQrCodesIdQueryParams(BaseModel):
    """Query parameter validation for delete_merchant_qr_codes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWalletOperatorLinksIdQueryParams(BaseModel):
    """Query parameter validation for get_wallet_operator_links_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBillPaymentsIdQueryParams(BaseModel):
    """Query parameter validation for get_bill_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBillPaymentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_bill_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAppSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_app_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWalletOperatorLinksIdQueryParams(BaseModel):
    """Query parameter validation for delete_wallet_operator_links_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWalletsIdQueryParams(BaseModel):
    """Query parameter validation for get_wallets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWalletsIdQueryParams(BaseModel):
    """Query parameter validation for delete_wallets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAppSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_app_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
