from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List
from .service import TagService
from .schemas import TagModel, TagCreateModel, TagAddModel
from src.auth.dependencies import RoleChecker
from src.db.main import get_session
from src.books.schemas import BookDetailsModel


tag_router = APIRouter()
tag_service = TagService()
user_role_checker = Depends(RoleChecker(['user','admin']))


@tag_router.get('/',response_model=List[TagModel],dependencies=[user_role_checker])
async def get_all_tags(session : AsyncSession = Depends(get_session)):
    try :
        tags =await tag_service.get_tags(session= session)
    except :
        raise HTTPException(status_code= status.HTTP_500_INTERNAL_SERVER_ERROR,detail="something went wrong")
    else:
        return tags
    

@tag_router.get('/{tag_uid}',response_model=TagModel,dependencies=[user_role_checker])
async def get_tag_by_id(tag_uid : str, session : AsyncSession = Depends(get_session)):
    try:
        tag = await tag_service.get_tag_by_uid(tag_uid, session)
    except HTTPException as e:
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
                            , content={"message" : "something went wrong"})
    return tag


@tag_router.post('/',response_model= TagModel
                 , status_code= status.HTTP_201_CREATED 
                 ,dependencies= [user_role_checker]
                 )
async def create_tag(tag_data : TagCreateModel, session : AsyncSession = Depends(get_session)):
    try:
        tag = await tag_service.create_tag(tag_obj= tag_data, session= session)
    except HTTPException as e :
        return JSONResponse(status_code= status.HTTP_500_INTERNAL_SERVER_ERROR
                            ,content={"message": "there was some server side error"})
    return tag


@tag_router.post('/{book_uid}',response_model=BookDetailsModel,dependencies=[user_role_checker])
async def add_tag_to_book(book_uid : str, tag_list : TagAddModel
                          , session : AsyncSession = Depends(get_session)):
    try:
        book = await tag_service.add_tag_to_book(book_uid= book_uid, tag_list=tag_list,session=session)
    except HTTPException as e :
        return JSONResponse(status_code= status.HTTP_500_INTERNAL_SERVER_ERROR
                            ,content={"message": "there was some server side error"})
    return book


@tag_router.put('/{tag_uid}',response_model=TagModel,dependencies=[user_role_checker])
async def update_tag(tag_uid : str, tag_data:TagCreateModel, session:AsyncSession = Depends(get_session)):
    try:
        tag =await tag_service.update_tag(tag_uid=tag_uid, tag_data=tag_data,session= session)
    except HTTPException as e:
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
                            , content={
                                'message' : 'something went wrong'
                            })
    return tag


@tag_router.delete('/{tag_uid}',status_code=status.HTTP_204_NO_CONTENT,dependencies=[user_role_checker])
async def delete_tag(tag_uid : str, session :AsyncSession= Depends(get_session)):
    try:
        flag =await tag_service.delete_tag(tag_uid=tag_uid, session= session)
    except HTTPException as e:
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
                            ,content={'message':'something went wrong'})
    if flag is not None:
        return flag
