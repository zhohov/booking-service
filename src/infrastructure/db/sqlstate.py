from enum import StrEnum


class SQLState(StrEnum):
    FOREIGN_KEY_VIOLATION = '23503'
    UNIQUE_VIOLATION = '23505'
