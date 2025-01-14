from typing import List, Optional

from sqlmodel import select
from api.core.menu.schemas import MenuCreateModel, MenuReadModel, MenuUpdate
from sqlmodel.ext.asyncio.session import AsyncSession
from api.core.menu.models import Menu

class MenuService:
      async def create_menu(self, menu_data: MenuCreateModel, session: AsyncSession):
        menu_data_dict = menu_data.model_dump()
        new_model = Menu(**menu_data_dict)
        session.add(new_model)
        await session.commit()
        return new_model
      async def get_menus_by_name(self, session: AsyncSession, name: str) -> Optional[Menu]:
        """
        Fetch a role by its name.
        """
        statement = select(Menu).where(Menu.name == name)
        result = await session.execute(statement)
        return result.scalar_one_or_none()
      async def get_all_menus(self, session: AsyncSession, query: Optional[str] = None) -> List[Menu]:
        statement = select(Menu)
        if query:
            statement = statement.where(Menu.name.ilike(f"%{query}%"))
        result = await session.execute(statement)
        return result.scalars().all()
        # result = await session.exec(select(Menu))
        # return result.all()

      async def get_menu(menu_id: int, session: AsyncSession) -> Menu | None:
        # Fetch a single record by primary key
        return await session.get(Menu, menu_id)
      
      async def update_menu(menu_id: int, menu_update: MenuUpdate, session: AsyncSession) -> Menu | None:
        # Fetch the menu to update
        query = select(Menu).where(Menu.id == menu_id)
        result = await session.exec(query)
        menu = result.first()
        if not menu:
            return None
        # Update the fields provided in the request
        for key, value in menu_update.dict(exclude_unset=True).items():
            setattr(menu, key, value)
        # Commit the changes
        session.add(menu)
        await session.commit()
        await session.refresh(menu)  # Refresh to get updated data from the database
        return menu
    
      async def delete_menu(menu_id: int, session: AsyncSession) -> bool:
        # Fetch the menu to ensure it exists
        query = select(Menu).where(Menu.id == menu_id)
        result = await session.exec(query)
        menu = result.first()
        if not menu:
            return False
        # Delete the menu
        await session.delete(menu)
        await session.commit()
        return True

