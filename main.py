from fastapi import FastAPI,Header
from typing import Optional
from pydantic import BaseModel

app  = FastAPI()

class BookData(BaseModel):
    author : str
    title : str

@app.get('/')
async def home():
    return {"message" : "hello - world"}

@app.get("/greet")
async def greet(name : Optional[str] = "user",age : int = 0) -> dict:
    return {"message" : f"welcome {name}","age" : age}

@app.post("/createbook")
async def create_book(book_data : BookData):
    return {
        "title" : book_data.title,
        "author" : book_data.author
    }

@app.get('/header')
async def get_header(accept : str = Header(None)
                     , content_type:str = Header(None)
                     ,user_agent : str = Header(None)
                     ,host : str = Header(None)):
    response_header = {}
    response_header["Accept"] = accept
    response_header["Content-Type"] = content_type
    response_header["User-Agent"] = user_agent
    response_header["Host"] = host
    return response_header

@app.delete('')
async def some():
    pass