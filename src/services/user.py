from src.errors import InvalidCurrentPasswordError, UserNotFoundError
from src.interfaces.auth import PasswordHasher
from src.interfaces.repositories import AbstractUserRepository
from src.models import User


class UserService:
    def __init__(
        self,
        users: AbstractUserRepository,
        password_hasher: PasswordHasher,
    ) -> None:
        self.users = users
        self.password_hasher = password_hasher

    async def change_password(
        self,
        user_id: int,
        current_password: str,
        new_password: str,
    ) -> None:
        user = await self.users.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError

        current_hash = user.password_hash
        if not await self.password_hasher.verify(
            current_password, current_hash
        ):
            raise InvalidCurrentPasswordError

        new_hash = await self.password_hasher.hash(new_password)
        if not await self.users.update_password_hash(
            user_id, current_hash, new_hash
        ):
            raise InvalidCurrentPasswordError

    async def get_user(self, user_id: int) -> User:
        user = await self.users.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError
        return user
