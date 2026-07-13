import pytest
from fastapi import HTTPException

from app.api.deps import require_permissions
from app.models.user import User


def test_require_permissions_allows_when_role_has_permission(test_user: User) -> None:
    dependency = require_permissions("patients:view")
    result = dependency(user=test_user)
    assert result is test_user


def test_require_permissions_denies_when_role_lacks_permission(test_user: User) -> None:
    dependency = require_permissions("admin:manage")
    with pytest.raises(HTTPException) as exc_info:
        dependency(user=test_user)
    assert exc_info.value.status_code == 403


def test_require_permissions_requires_all_codes(test_user: User) -> None:
    dependency = require_permissions("patients:view", "admin:manage")
    with pytest.raises(HTTPException):
        dependency(user=test_user)
