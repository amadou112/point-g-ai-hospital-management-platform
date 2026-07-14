from app.db.base_class import Base
from app.models import (  # noqa: F401
    Admission,
    AuditLog,
    Bed,
    Department,
    Employee,
    Patient,
    Permission,
    Role,
    Room,
    User,
)

__all__ = ["Base"]
