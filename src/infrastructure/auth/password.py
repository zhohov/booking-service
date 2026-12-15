from asyncio import to_thread

from pwdlib import PasswordHash

from src.interfaces.auth import PasswordHasher


class Argon2PasswordHasher(PasswordHasher):
    """
    Реализация сервиса для работы с хэшированием пароля
    """

    def __init__(self) -> None:
        self.hasher = PasswordHash.recommended()

    async def hash(self, password: str) -> str:
        return await to_thread(self.hasher.hash, password)

    async def verify(self, password: str, password_hash: str) -> bool:
        return await to_thread(self.hasher.verify, password, password_hash)
