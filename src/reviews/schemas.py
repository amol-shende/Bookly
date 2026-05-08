from pydantic import BaseModel, Field
import uuid
from datetime import datetime
from typing import Optional

class ReviewCreateModel(BaseModel):
    review_text : str
    rating : int = Field(le=5)
    
class ReviewModel(BaseModel):
    uid : uuid.UUID
    review_text : str
    rating : int = Field(le=5)
    user_uid : Optional[uuid.UUID]
    book_uid : Optional[uuid.UUID]
    created_at : datetime
    updated_at : datetime