from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from fastapi.exceptions import HTTPException
from fastapi import status
from .schemas import ReviewCreateModel
from src.db.models import Review
from src.auth.service import UserService
from src.books.service import BookService

user_service = UserService()
book_service = BookService()

class ReviewService():

    async def create_review(self
                            , review_data : ReviewCreateModel
                            , user_email : str
                            , book_uid : str
                            , session : AsyncSession):
        try:
            user = await user_service.get_user_by_email(user_email,session)
            book = await book_service.get_book(book_uid,session)
            
            if user is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="user does not exists")

            if book is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="book does not exists")
            
            review_data_dict = review_data.model_dump()
            new_review = Review( **review_data_dict )
            new_review.user_uid = user.uid
            new_review.book_uid = book_uid
            new_review.user = user
            new_review.book = book
            session.add(new_review)
            await session.commit()
            return new_review
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="something went wrong"
                )


    async def get_review(self, review_uid : str, session : AsyncSession):
        try:
            statement = select(Review).where(Review.uid == review_uid)
            result = await session.exec(statement=statement)
            review = result.first()

            if review is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="book not found")
            
            return review
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
                                ,detail="something went wrong")
    

    async def get_all_reviews(self, session :AsyncSession):
        try:
            statement = select(Review).order_by(Review.created_at)
            result = await session.exec(statement=statement)
            return result.all()
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
                                ,detail="something went wrong")


    async def delete_review(self,user_uid : str, review_uid : str, session : AsyncSession):
        review = await self.get_review(review_uid= review_uid, session= session)
        if review is not None:
            if review.user_uid == user_uid:
                await session.delete(review)
                await session.commit()
                return {}
            else:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN
                                    ,detail="you are not authorized to delete this review")
        else:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="review does not exists!")
