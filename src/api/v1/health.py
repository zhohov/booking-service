from fastapi import APIRouter

router = APIRouter(tags=['Состояние сервиса'])


@router.get('/health', summary='Проверить доступность API')
async def health() -> dict[str, str]:
    """Возвращает статус приложения."""
    return {'status': 'ok'}
