from fastapi import FastAPI
from contextlib import asynccontextmanager

from api.core.websocket.routes import websocket_route
from api.db.main import init_db
from api.utility.errors import register_all_errors
from api.utility.middleware import register_middleware
from api.core.auth.routes import auth_router
from api.core.menu.routes import menus_router
from fastapi.staticfiles import StaticFiles


from api.core.roles.routes import role_router
from api.core.permissions.routes import permission_router
from api.core.user_logs.routes import user_logs_router
from api.core.workflows.routes import workflow_router
from api.core.file.routes import file_router
from api.core.todo.routes import todo_router 
from api.core.error_logs.routes import error_log_router
from api.core.activity_log.routes import activity_log_router


# from book.routers import book_router
# from reviews.routes import review_router
# from tags.routes import tags_router


@asynccontextmanager
async def life_span(app: FastAPI):
    print("server is starting....")
    await init_db()
    yield
    print("server has been stopped")


version = "v1"
version_prefix = f"/api/{version}"

app = FastAPI(
    title="BECO API Documentations",
    description="BECO POWERING SOMALIA",
    docs_url=f"{version_prefix}/docs",
    lifespan=life_span
)





app.mount("/static", StaticFiles(directory="static"), name="static")



register_all_errors(app)

register_middleware(app)






app.include_router(auth_router, prefix=f"{version_prefix}/auth", tags=["auth"])
app.include_router(menus_router, prefix=f"{version_prefix}", tags=["Menus"])
app.include_router(user_logs_router, prefix=f"{version_prefix}", tags=["UserLogs"])
app.include_router(role_router, prefix=f"{version_prefix}/roles", tags=["Roles"])
app.include_router(permission_router, prefix=f"{version_prefix}/permission", tags=["Permissions"])
app.include_router(websocket_route, prefix=f"{version_prefix}/ws", tags=["WebSocket"])
app.include_router(workflow_router, prefix=f"{version_prefix}/workflows", tags=["Workflows"])
app.include_router(file_router, prefix=f"{version_prefix}/files", tags=["Files"])
app.include_router(todo_router, prefix=f"{version_prefix}/todo", tags=["TODOS"])
app.include_router(error_log_router, prefix=f"{version_prefix}/error-ogs", tags=["Errors"])
app.include_router(activity_log_router, prefix=f"{version_prefix}/logs", tags=["Activity Logs"])
# app.include_router(review_router, prefix=f"{version_prefix}/reviews", tags=["reviews"])
# app.include_router(tags_router, prefix=f"{version_prefix}/tags", tags=["tags"])
