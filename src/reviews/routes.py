from fastapi import APIRouter, Depends, status
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List
from .service import ReviewService
from src.db.main import get_session
from .schemas import ReviewCreateModel, ReviewModel
from src.db.models import Review, User
from src.auth.dependencies import get_current_user

review_router = APIRouter()
review_service = ReviewService()

@review_router.post('/{book_uid}',response_model=ReviewModel)
async def create_review(book_uid : str
                ,review_data : ReviewCreateModel
                ,user : User = Depends(get_current_user)
                ,session : AsyncSession = Depends(get_session)
                ):
    email = user.email
    print(f'email is  {email}')
    review = await review_service.create_review(review_data=review_data
                                                ,user_email=email
                                                ,book_uid=book_uid
                                                ,session=session)
    return review


@review_router.get('/{review_uid}',response_model=ReviewModel)
async def get_review_by_uid(review_uid : str
                            ,user : User = Depends(get_current_user)
                            , session : AsyncSession = Depends(get_session)):
    review = await review_service.get_review(review_uid= review_uid , session= session)
    return review
    

@review_router.get('/', response_model=List[ReviewModel])
async def get_all_reviews(user : User = Depends(get_current_user)
                          ,session : AsyncSession = Depends(get_session)):
    review_list = await review_service.get_all_reviews(session= session)
    return review_list


@review_router.delete('/{review_uid}',status_code=status.HTTP_204_NO_CONTENT)
async def delete_review(review_uid : str
                        , current_user : User = Depends(get_current_user)
                        , session :AsyncSession = Depends(get_session)
                        ):
    try:
        user_uid = current_user.uid
        review = await review_service.delete_review(user_uid= user_uid
                                                    , review_uid= review_uid
                                                    , session= session)
        return review
    except HTTPException as e:
        return JSONResponse(content={
            "message" : "error occured"
        })