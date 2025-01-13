from fastapi import APIRouter, HTTPException, Depends, status
from sqlmodel import Session, select
from typing import List
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse
from sqlmodel.ext.asyncio.session import AsyncSession
from api.core.menu.models import Menu
from api.core.menu.schemas import MenuCreateModel, MenuReadModel, MenuUpdate
from api.core.menu.service import MenuService
from api.db.main import get_session

menus_router = APIRouter()
menu_service = MenuService()


@menus_router.post("/menus/", status_code=status.HTTP_201_CREATED)
async def create_menu(menu_data: MenuCreateModel, session: AsyncSession = Depends(get_session)):
    new_menu = await menu_service.create_menu(menu_data, session)

    return {
        "message": "Menu Created Successfully !",
        "name": new_menu.name,
        "icon": new_menu.icon,
        "url": new_menu.url,
        "sort_by": new_menu.sort_by,
        "parent_id": new_menu.parent_id
    }

# get All menus


@menus_router.get("/menus/", response_model=List[Menu])
async def get_menus(session: AsyncSession = Depends(get_session)):
    menus = await MenuService.get_menus(session=session)
    return menus


@menus_router.get("/menus/{menu_id}", response_model=Menu)
async def get_menu(menu_id: int, session: AsyncSession = Depends(get_session)):
    menu = await MenuService.get_menu(menu_id=menu_id, session=session)
    if not menu:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Menu with ID {menu_id} not found"
        )
    return menu


@menus_router.put("/menus/{menu_id}", response_model=Menu)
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


@menus_router.delete("/menus/{menu_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_menu(menu_id: int, session: AsyncSession = Depends(get_session)):
    # Call the service method to delete the menu
    menu_deleted = await MenuService.delete_menu(menu_id=menu_id, session=session)
    if not menu_deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Menu with ID {menu_id} not found"
        )
