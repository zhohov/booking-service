from datetime import timedelta

import pytest

from src.errors import InvalidTokenError
from src.infrastructure.auth import JWTService

SECRET = 'local-secret-for-token-unit-tests-only'


@pytest.fixture
def tokens():
    return JWTService(SECRET)


def test_access_token_identifies_user(tokens):
    assert tokens.verify_access_token(tokens.create_access_token(42)) == 42


def test_refresh_token_identifies_user(tokens):
    assert tokens.verify_refresh_token(tokens.create_refresh_token(42)) == 42


def test_refresh_token_cannot_authorize_requests(tokens):
    with pytest.raises(InvalidTokenError):
        tokens.verify_access_token(tokens.create_refresh_token(42))


def test_expired_access_token(tokens):
    expired = JWTService(SECRET, access_ttl=timedelta(seconds=-5))
    with pytest.raises(InvalidTokenError):
        tokens.verify_access_token(expired.create_access_token(42))


def test_token_signed_with_another_key(tokens):
    other = JWTService('a-different-key-for-token-unit-tests')
    with pytest.raises(InvalidTokenError):
        tokens.verify_refresh_token(other.create_refresh_token(42))
