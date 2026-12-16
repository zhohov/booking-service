class ApplicationError(Exception):
    message: str

    def __init__(self) -> None:
        super().__init__(self.message)


class EmailAlreadyRegisteredError(ApplicationError):
    message = 'Email уже зарегистрирован'


class InvalidCredentialsError(ApplicationError):
    message = 'Неверный email или пароль'


class InvalidTokenError(ApplicationError):
    message = 'Недействительный или просроченный токен'


class UserNotFoundError(ApplicationError):
    message = 'Пользователь не найден'


class InvalidCurrentPasswordError(ApplicationError):
    message = 'Неверный текущий пароль'


class AdminRequiredError(ApplicationError):
    message = 'Недостаточно прав'


class CityNotFoundError(ApplicationError):
    message = 'Город не найден'


class HotelNotFoundError(ApplicationError):
    message = 'Отель не найден'


class RoomNotFoundError(ApplicationError):
    message = 'Номер не найден'


class RoomAlreadyExistsError(ApplicationError):
    message = 'В этом отеле уже есть такой номер'


class HotelHasRoomsError(ApplicationError):
    message = 'Нельзя удалить отель, пока в нем есть номера'


class RoomHasBookingsError(ApplicationError):
    message = 'Нельзя удалить номер, для которого есть бронирования'


class BookingNotFoundError(ApplicationError):
    message = 'Бронирование не найдено'


class RoomUnavailableError(ApplicationError):
    message = 'Номер занят на выбранные даты'


class InvalidBookingStatusError(ApplicationError):
    message = 'Операция недоступна в текущем статусе бронирования'
