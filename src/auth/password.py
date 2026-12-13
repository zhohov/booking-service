from abc import ABC, abstractmethod
from asyncio import to_thread

from pwdlib import PasswordHash


class PasswordHasher(ABC):
    @abstractmethod
    async def hash(self, password: str) -> str:
        raise NotImplementedError

    @abstractmethod
    async def verify(self, password: str, password_hash: str) -> bool:
        raise NotImplementedError


class Argon2PasswordHasher(PasswordHasher):
    def __init__(self) -> None:
        self.hasher = PasswordHash.recommended()

    async def hash(self, password: str) -> str:
        return await to_thread(self.hasher.hash, password)

    async def verify(self, password: str, password_hash: str) -> bool:
        return await to_thread(self.hasher.verify, password, password_hash)
