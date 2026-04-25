from datetime import date, timedelta

from sqlalchemy import and_, extract, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import Contact
from src.schemas.contacts import ContactCreate, ContactUpdate


async def get_contacts(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
    first_name: str | None = None,
    last_name: str | None = None,
    email: str | None = None,
) -> list[Contact]:
    stmt = select(Contact)
    if first_name:
        stmt = stmt.where(Contact.first_name.ilike(f"%{first_name}%"))
    if last_name:
        stmt = stmt.where(Contact.last_name.ilike(f"%{last_name}%"))
    if email:
        stmt = stmt.where(Contact.email.ilike(f"%{email}%"))
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_contact(db: AsyncSession, contact_id: int) -> Contact | None:
    result = await db.execute(select(Contact).where(Contact.id == contact_id))
    return result.scalar_one_or_none()


async def create_contact(db: AsyncSession, body: ContactCreate) -> Contact:
    contact = Contact(**body.model_dump())
    db.add(contact)
    await db.commit()
    await db.refresh(contact)
    return contact


async def update_contact(db: AsyncSession, contact_id: int, body: ContactUpdate) -> Contact | None:
    contact = await get_contact(db, contact_id)
    if contact is None:
        return None
    for field, value in body.model_dump().items():
        setattr(contact, field, value)
    await db.commit()
    await db.refresh(contact)
    return contact


async def remove_contact(db: AsyncSession, contact_id: int) -> Contact | None:
    contact = await get_contact(db, contact_id)
    if contact is None:
        return None
    await db.delete(contact)
    await db.commit()
    return contact


async def get_upcoming_birthdays(db: AsyncSession) -> list[Contact]:
    today = date.today()
    # Build list of (month, day) tuples for the next 7 days (inclusive today)
    upcoming = [(today + timedelta(days=i)) for i in range(7)]
    conditions = [
        and_(
            extract("month", Contact.birthday) == d.month,
            extract("day", Contact.birthday) == d.day,
        )
        for d in upcoming
    ]
    stmt = select(Contact).where(or_(*conditions))
    result = await db.execute(stmt)
    return list(result.scalars().all())
