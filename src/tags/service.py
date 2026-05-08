from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from fastapi.exceptions import HTTPException
from fastapi import status
from typing import List
from src.db.models import Tag
from .schemas import TagCreateModel, TagAddModel
from src.books.service import BookService
from src.errors import (
    TagAlreadyExists,
    BookNotFound,
    TagNotFound
)

book_service = BookService()

class TagService():

    async def create_tag(self, tag_obj : TagCreateModel, session : AsyncSession):
        statement = select(Tag).where(Tag.name == tag_obj.name)
        result = await session.exec(statement=statement)
        tag = result.first()

        if tag is not None:
            raise TagAlreadyExists()
        
        tag_data_dict = tag_obj.model_dump()
        new_tag = Tag(**tag_data_dict)
        session.add(new_tag)
        await session.commit()
        return new_tag
    

    async def add_tag_to_book(self, book_uid : str, tag_list : TagAddModel, session : AsyncSession ):
        book = await book_service.get_book(uid= book_uid, session= session)

        if book is None:
            raise BookNotFound()
        
        for tag_item in tag_list.tags:
            result  = await  session.exec(select(Tag).where(Tag.name == tag_item.name))
            tag = result.one_or_none()
            
            if not tag:
                tag = Tag(name=tag_item.name)
            book.tags.append(tag)

        # session.add(book)
        await session.commit()
        await session.refresh(book)
        return book


    async def get_tags(self, session : AsyncSession):
        statement = select(Tag).order_by(Tag.created_at)
        result = await session.exec(statement=statement)
        list_tags = result.all()
        return list_tags


    async def get_tag_by_uid(self, uid : str, session :AsyncSession):
        statement = select(Tag).where(Tag.uid == uid)
        result = await session.exec(statement= statement)
        tag = result.first()

        if tag is None:
            raise TagNotFound()

        return tag
    

    async def update_tag(self, tag_uid : str, tag_data : TagCreateModel, session : AsyncSession):
        tag = await self.get_tag_by_uid(tag_uid, session)

        if not tag:
            raise 
        tag.name = tag_data.name
        await session.commit()
        await session.refresh(tag)
        return tag


    async def delete_tag(self, tag_uid : str, session : AsyncSession):
        tag = await self.get_tag_by_uid(tag_uid, session)

        if not tag:
            raise TagNotFound()
        await session.delete(tag)
        await session.commit()
        return {}
