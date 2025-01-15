from fastapi import APIRouter, HTTPException, Depends, Query, status
from sqlmodel import Session, select
from typing import List, Optional
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse
from sqlmodel.ext.asyncio.session import AsyncSession
from api.core.menu.models import Menu
from api.core.menu.schemas import MenuCreateModel, MenuReadModel, MenuUpdate, PaginatedMenusResponse
from api.core.menu.service import MenuService
from api.db.main import get_session
from api.utility.dependencies import RoleChecker

menus_router = APIRouter()
menu_service = MenuService()


@menus_router.post("/menus/", status_code=status.HTTP_201_CREATED,dependencies=[
    Depends(RoleChecker(allowed_permissions=["add_menus"]))])
async def create_menu(menu_data: MenuCreateModel, session: AsyncSession = Depends(get_session)):
    existing_menu = await menu_service.get_menus_by_name(session, menu_data.name)
    if existing_menu:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Menu with this name already exists."
        )
    # menu = Menu(**menu_data.model_dump())
    # return await menu_service.create_menu(session, menu_data)
    new_menu = await menu_service.create_menu(menu_data, session)

    return {
        "message": "Menu Created Successfully !",
        "new_menu": new_menu,
    }

# get All menus


@menus_router.get("/menus/", response_model=PaginatedMenusResponse,dependencies=[
    Depends(RoleChecker(allowed_permissions=["menus"]))])
async def get_menus(
    query: Optional[str] = Query(None),
    limit: int = Query(10, description="Limit the number of Menus returned"),
    offset: int = Query(0, description="Offset for pagination"),
    session: AsyncSession = Depends(get_session)
    ):
    
    menus = await menu_service.get_all_menus(session, query=query)
    total = len(menus)
    paginated_menus = menus[offset: offset + limit] if limit != -1 else menus
    return {
        "menus": paginated_menus,
        "total": total,
        "limit": limit,
        "offset": offset,
        "query": query,
    }
    # menus = await MenuService.get_all_menus(session=session)
    # return menus


@menus_router.get(
    "/menus/{menu_id}",
    response_model=Menu,
    dependencies=[Depends(RoleChecker(allowed_permissions=["menus"]))]
)
async def get_menu(menu_id: int, session: AsyncSession = Depends(get_session)):
    menu = await MenuService.get_menu(menu_id=menu_id, session=session)
    if not menu:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Menu with ID {menu_id} not found"
        )
    return menu


@menus_router.put(
    "/menus/{menu_id}",
    response_model=Menu,
    dependencies=[Depends(RoleChecker(allowed_permissions=["update_menus"]))]
)
async def update_menu(
    menu_id: int,
    menu_update: MenuUpdate,
    session: AsyncSession = Depends(get_session)
):
    # Call the service method to update the menu
    updated_menu = await MenuService.update_menu(
        menu_id=menu_id,
        menu_update=menu_update,
        session=session
    )
    if not updated_menu:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Menu with ID {menu_id} not found"
        )
    return updated_menu


@menus_router.delete(
    "/menus/{menu_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(RoleChecker(allowed_permissions=["delete_menus"]))]
)
async def delete_menu(menu_id: int, session: AsyncSession = Depends(get_session)):
    # Call the service method to delete the menu
    menu_deleted = await MenuService.delete_menu(menu_id=menu_id, session=session)
    if not menu_deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Menu with ID {menu_id} not found"
        )
