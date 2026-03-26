from datetime import datetime

from sqlalchemy import DATE, DECIMAL, TEXT, TIMESTAMP, VARCHAR
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Customer(Base):
    __tablename__ = "customers"

    customer_id: Mapped[str] = mapped_column(VARCHAR(50), primary_key=True)
    first_name: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    last_name: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    email: Mapped[str] = mapped_column(VARCHAR(255), nullable=False)
    phone: Mapped[str | None] = mapped_column(VARCHAR(20), nullable=True)
    address: Mapped[str | None] = mapped_column(TEXT, nullable=True)
    date_of_birth: Mapped[datetime | None] = mapped_column(DATE, nullable=True)
    account_balance: Mapped[float | None] = mapped_column(DECIMAL(15, 2), nullable=True)
    created_at: Mapped[datetime | None] = mapped_column(TIMESTAMP, nullable=True)
