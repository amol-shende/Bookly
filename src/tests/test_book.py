from src.books.schemas import BookCreateModel
import uuid

def test_create_book(fake_session, fake_book_service, test_client):
    book_create_data = {
              "title": "Odyssey",
              "author": "homer",
              "publisher": "Maple press",
              "published_date": "1953-07-12",
              "page_count": 225,
              "language": "english"
            }
    
    response = test_client.post(
        url="/api/v1/books",
        json=book_create_data
    )

    book_data = BookCreateModel(**book_create_data)
    fake_uuid = uuid.uuid4()

    assert fake_book_service.create_book_called_once()
    assert fake_book_service.create_book_called_once_with(book_data,fake_uuid,fake_session)


def test_get_all_books(fake_session,fake_book_service, test_client):
    response = test_client.get(
        url="/api/v1/books/"
    )

    assert fake_book_service.get_all_books_called_once()
    assert fake_book_service.get_all_books_called_once_with(fake_session)