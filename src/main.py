import uvicorn
from fastapi import APIRouter, FastAPI

from src.api import routers


def create_app(
    title: str,
    routers: list[APIRouter] = []
) -> FastAPI:
    app = FastAPI(title=title)

    for router in routers:
        app.include_router(router)

    return app


app = create_app(title='booking-service', routers=routers)

if __name__ == '__main__':
    uvicorn.run('src.main:app', host='0.0.0.0', port=8000, reload=True)
