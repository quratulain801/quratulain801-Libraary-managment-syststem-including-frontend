from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Book(BaseModel):
    id: str
    title: str
    author: str
    copies_total: int
    copies_available: int
class BookCreate(BaseModel):
    title: str
    author: str
    copies: int
class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    copies: Optional[int] = None
books: List[Book] = []
counter = 1
@app.post("/books", response_model=Book)
def add_book(book_data: BookCreate):
    """Create a new book"""
    global counter
    if not (1 <= book_data.copies <= 20):
        raise HTTPException(status_code=400, detail="Copies must be between 1 and 20")

    book_id = f"B{counter:03}"
    counter += 1

    book = Book(
        id=book_id,
        title=book_data.title.strip(),
        author=book_data.author.strip(),
        copies_total=book_data.copies,
        copies_available=book_data.copies
    )
    books.append(book)
    return book

@app.get("/books", response_model=List[Book])
def get_all_books():
    """Get all books"""
    return books

@app.get("/books/search", response_model=List[Book])
def search_books(keyword: str, by: str = "title"):
    """Search books by title or author"""
    keyword = keyword.lower()
    if by not in ["title", "author"]:
        raise HTTPException(status_code=400, detail="Invalid search type")

    result = [b for b in books if keyword in getattr(b, by).lower()]
    if not result:
        raise HTTPException(status_code=404, detail="No matching books found")
    return result

@app.put("/books/{book_id}", response_model=Book)
def update_book(book_id: str, book_update: BookUpdate):
    """Update book details"""
    for book in books:
        if book.id == book_id:
            if book_update.title:
                book.title = book_update.title
            if book_update.author:
                book.author = book_update.author
            if book_update.copies is not None:
                diff = book_update.copies - book.copies_total
                book.copies_total = book_update.copies
                book.copies_available += diff
            return book
    raise HTTPException(status_code=404, detail="Book not found")

@app.delete("/books/{book_id}")
def delete_book(book_id: str):
    """Delete a book"""
    for book in books:
        if book.id == book_id:
            books.remove(book)
            return {"message": f"Book {book_id} deleted successfully"}
    raise HTTPException(status_code=404, detail="Book not found")
