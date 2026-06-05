from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AppSettings(Base):
    __tablename__ = "app_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    language = Column(String)
    push_notifications_enabled = Column(Integer)
    sms_notifications_enabled = Column(Integer)
    biometric_login_enabled = Column(Integer)
    dark_mode_enabled = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AuditLogs(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    action = Column(String)
    ip_address = Column(String, nullable=True)
    device_info = Column(String, nullable=True)
    metadata = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BillPayments(Base):
    __tablename__ = "bill_payments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    transaction_id = Column(Integer)
    service_provider = Column(String)
    service_type = Column(String)
    account_reference = Column(String)
    amount_cdf = Column(Float)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class KycDocuments(Base):
    __tablename__ = "kyc_documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    document_type = Column(String)
    document_url = Column(String)
    verification_status = Column(String)
    reviewed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    rejection_reason = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MerchantAnalyticsSnapshots(Base):
    __tablename__ = "merchant_analytics_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    merchant_user_id = Column(Integer)
    snapshot_date = Column(String)
    total_revenue_cdf = Column(Float)
    total_revenue_usd = Column(Float)
    transaction_count = Column(Integer)
    unique_customers = Column(Integer)
    peak_hour = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MerchantProfiles(Base):
    __tablename__ = "merchant_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    merchant_display_name = Column(String)
    logo_url = Column(String, nullable=True)
    business_category = Column(String, nullable=True)
    market_location = Column(String, nullable=True)
    is_verified = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MerchantQrCodes(Base):
    __tablename__ = "merchant_qr_codes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    merchant_user_id = Column(Integer)
    qr_type = Column(String)
    encoded_payload = Column(String)
    amount_cdf = Column(Float, nullable=True)
    is_active = Column(Integer)
    scan_count = Column(Integer)
    expires_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    transaction_id = Column(Integer, nullable=True)
    notification_type = Column(String)
    title = Column(String)
    body = Column(String)
    language = Column(String)
    is_read = Column(Integer)
    delivery_channel = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    full_name = Column(String)
    preferred_language = Column(String)
    kyc_tier = Column(Integer)
    phone_number = Column(String, nullable=True)
    account_type = Column(String)
    pin_hash = Column(String, nullable=True)
    biometric_enabled = Column(Integer)
    avatar_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Transactions(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sender_wallet_id = Column(Integer, nullable=True)
    receiver_wallet_id = Column(Integer, nullable=True)
    amount_cdf = Column(Float)
    amount_usd = Column(Float, nullable=True)
    fee_cdf = Column(Float)
    transaction_type = Column(String)
    status = Column(String)
    qr_code_id = Column(Integer, nullable=True)
    reference_code = Column(String, nullable=True)
    description = Column(String, nullable=True)
    receipt_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WalletOperatorLinks(Base):
    __tablename__ = "wallet_operator_links"

    id = Column(Integer, primary_key=True, autoincrement=True)
    wallet_id = Column(Integer)
    operator_name = Column(String)
    operator_account_number = Column(String)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Wallets(Base):
    __tablename__ = "wallets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    balance_cdf = Column(Float)
    balance_usd = Column(Float)
    daily_limit_cdf = Column(Float)
    monthly_limit_cdf = Column(Float)
    status = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


