"""
PROG315 - Object-Oriented Programming 2
Individual Assignment: Basic API Structure for Limkokwing Library
Student: MOMOH KANU
Student ID: [905005349]
Date: April 2026

This module implements a RESTful API for library management with:
- 4 Endpoints (GET /books, POST /borrow, POST /return, GET /users/{id}/overdue)
- Async/await concurrency handling
- Type annotations via Pydantic
- Race condition protection using asyncio.Lock
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Initialize FastAPI app with metadata for documentation
app = FastAPI(
    title="Limkokwing University Library API",
    description="OBJECT ORIENTED PROGRAMMING 2 ASSIGNMENT 1",
    version="1.0.0",
    contact={
        "name": "MOMOH KANU",
        "email": "maxymomohkanu@gmail.com",
    }
)


# PYDANTIC MODELS (Type Annotations & Validation)
class Book(BaseModel):
    """Book data model with complete type annotations."""
    id: int
    title: str
    author: str
    category: str
    available: bool
    borrowed_by: Optional[int] = None
    due_date: Optional[str] = None


class TransactionRequest(BaseModel):
    """Request model for borrow and return operations."""
    user_id: int
    book_id: int


class BorrowResponse(BaseModel):
    """Response model for successful borrow operation."""
    status: str
    message: str
    due_date: str
    book_title: str


class ReturnResponse(BaseModel):
    """Response model for successful return operation with fine calculation."""
    status: str
    message: str
    fine_incurred: float
    book_title: str


class OverdueResponse(BaseModel):
    """Response model for overdue books query."""
    user_id: int
    overdue_books: List[dict]
    total_fine: float


# asyncio.Lock prevents race conditions when multiple users 
# attempt to borrow the exact same book simultaneously.
db_lock = asyncio.Lock()

# Fine rate: Le 5.00 per day overdue
FINE_PER_DAY = 5.0
LOAN_PERIOD_DAYS = 14

# LIBRARY BOOKS RECORD
library_db = {
    "books": {
        101: {
            "id": 101,
            "title": "Object-Oriented Programming in Python",
            "author": "Michael Goldwasser",
            "category": "Technology",
            "available": True,
            "borrowed_by": None,
            "due_date": None
        },
        102: {
            "id": 102,
            "title": "Clean Architecture: A Craftsman's Guide",
            "author": "Robert C. Martin",
            "category": "Technology",
            "available": True,
            "borrowed_by": None,
            "due_date": None
        },
        103: {
            "id": 103,
            "title": "The Design of Everyday Things",
            "author": "Don Norman",
            "category": "Design",
            "available": True,
            "borrowed_by": None,
            "due_date": None
        },
        104: {
            "id": 104,
            "title": "Things Fall Apart",
            "author": "Chinua Achebe",
            "category": "Fiction",
            "available": True,
            "borrowed_by": None,
            "due_date": None
        },

        105: {
            "id": 105,
            "title": "Half of a Yellow Sun",
            "author": "Chimamanda Ngozi Adichie",
            "category": "Fiction",
            "available": True,
            "borrowed_by": None,
            "due_date": None
        },

        106: { 
            "id": 106,
            "title": "Computer Science",
            "author": "By Maxy Momoh Kanu",
            "category": "Fiction",
            "available": True,
            "borrowed_by": None,
            "due_date": None
        }
    },
    "users": {
        405: {"name": "MOMOH KANU", "borrowed_books": []},
        406: {"name": "MR. AMADU JALLOH", "borrowed_books": []},
        407: {"name": "MAXIMUS KANU", "borrowed_books": []}
    },
    "borrow_history": []  # Tracks borrow dates for fine calculation
}


# ENDPOINT 1: GET /api/v1/books
# HTTP Method: GET
# Purpose: Search books by title, author, or category
@app.get("/api/v1/books", response_model=List[dict])
async def search_books(
    title: Optional[str] = None,
    author: Optional[str] = None,
    category: Optional[str] = None
) -> List[dict]:
    """
    Searches for books in the library catalog.
    
    Query Parameters:
    - title: Filter by book title (case-insensitive partial match)
    - author: Filter by author name (case-insensitive partial match)
    - category: Filter by category (case-insensitive partial match)
    
    Returns:
    - List of book objects matching the search criteria
    - Empty list if no matches found
    - All books if no filters are provided
    """
    results = []
    
    for book_id, book in library_db["books"].items():
        matches = True
        
        # FIXED: Proper case-insensitive comparison (both lowercase)
        if title and title.lower() not in book["title"].lower():
            matches = False
        if author and author.lower() not in book["author"].lower():
            matches = False
        if category and category.lower() not in book["category"].lower():
            matches = False
            
        if matches:
            # FIXED: Correct dictionary key access (no .upper() on keys)
            results.append({
                "id": book["id"],
                "title": book["title"],
                "author": book["author"],
                "category": book["category"],
                "available": book["available"]
            })
    
    return results


# ENDPOINT 2: POST /api/v1/borrow
# HTTP Method: POST
# Purpose: Borrow a book with concurrency protection
@app.post("/api/v1/borrow", response_model=BorrowResponse)
async def borrow_book(request: TransactionRequest) -> BorrowResponse:
    """
    Processes a book borrowing request.
    
    Request Body:
    - user_id: ID of the user borrowing the book
    - book_id: ID of the book to borrow
    
    Returns:
    - Success message with due date
    - Error if book unavailable or not found
    
    Concurrency: Uses asyncio.Lock to prevent two users
    from borrowing the same book simultaneously.
    """
    async with db_lock:  # CRITICAL: Prevents race conditions
        book = library_db["books"].get(request.book_id)
        user = library_db["users"].get(request.user_id)
        
        if not book:
            raise HTTPException(status_code=404, detail=f"Book with ID {request.book_id} not found")
        
        if not user:
            raise HTTPException(status_code=404, detail=f"User with ID {request.user_id} not found")
        
        if not book["available"]:
            raise HTTPException(
                status_code=400,
                detail=f"Book '{book['title']}' is currently borrowed by User {book['borrowed_by']}"
            )
        
        # Simulate database operation delay (demonstrates async capability)
        await asyncio.sleep(0.5)
        
        # Calculate due date
        due_date = datetime.now() + timedelta(days=LOAN_PERIOD_DAYS)
        due_date_str = due_date.strftime("%Y-%m-%d")
        
        # Update book state
        book["available"] = False
        book["borrowed_by"] = request.user_id
        book["due_date"] = due_date.isoformat()
        
        # Update user record
        user["borrowed_books"].append(request.book_id)
        
        # Record for fine tracking
        library_db["borrow_history"].append({
            "book_id": request.book_id,
            "user_id": request.user_id,
            "borrow_date": datetime.now().isoformat(),
            "due_date": due_date.isoformat()
        })
    
    return BorrowResponse(
        status="success",
        message=f"Book borrowed successfully. Due in {LOAN_PERIOD_DAYS} days.",
        due_date=due_date_str,
        book_title=book["title"]
    )



# ENDPOINT 3: POST /api/v1/return
# HTTP Method: POST
# Purpose: Return a book and calculate overdue fines
@app.post("/api/v1/return", response_model=ReturnResponse)
async def return_book(request: TransactionRequest) -> ReturnResponse:
    """
    Processes a book return and calculates any overdue fines.
    
    Request Body:
    - user_id: ID of the user returning the book
    - book_id: ID of the book to return
    
    Returns:
    - Success message with fine amount (if any)
    - Error if book not borrowed by this user
    
    Fine Calculation: Le 5.00 per day beyond the 14-day loan period
    """
    async with db_lock:
        book = library_db["books"].get(request.book_id)
        user = library_db["users"].get(request.user_id)
        
        if not book:
            raise HTTPException(status_code=404, detail=f"Book with ID {request.book_id} not found")
        
        if not user:
            raise HTTPException(status_code=404, detail=f"User with ID {request.user_id} not found")
        
        if book["available"]:
            raise HTTPException(status_code=400, detail="Book is not currently borrowed")
        
        if book["borrowed_by"] != request.user_id:
            raise HTTPException(
                status_code=400,
                detail=f"Book was borrowed by User {book['borrowed_by']}, not User {request.user_id}"
            )
        
        # Calculate overdue fine
        fine = 0.0
        if book["due_date"]:
            due_date = datetime.fromisoformat(book["due_date"])
            today = datetime.now()
            if today > due_date:
                days_overdue = (today - due_date).days
                fine = days_overdue * FINE_PER_DAY
        
        # Simulate database update delay
        await asyncio.sleep(0.5)
        
        # Reset book state
        book["available"] = True
        book["borrowed_by"] = None
        book["due_date"] = None
        
        # Update user record
        if request.book_id in user["borrowed_books"]:
            user["borrowed_books"].remove(request.book_id)
    
    return ReturnResponse(
        status="success",
        message="Book returned successfully.",
        fine_incurred=fine,
        book_title=book["title"]
    )



# ENDPOINT 4: GET /api/v1/users/{user_id}/overdue
# HTTP Method: GET
# Purpose: Check overdue books and total fine for a user
@app.get("/api/v1/users/{user_id}/overdue", response_model=OverdueResponse)
async def get_overdue_books(user_id: int) -> OverdueResponse:
    """
    Retrieves all overdue books and calculates total fine for a specific user.
    
    Path Parameter:
    - user_id: ID of the user to check
    
    Returns:
    - List of overdue books with individual fines
    - Total accumulated fine amount
    """
    user = library_db["users"].get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"User with ID {user_id} not found")
    
    overdue_books = []
    total_fine = 0.0
    today = datetime.now()
    
    for record in library_db["borrow_history"]:
        if record["user_id"] == user_id:
            book = library_db["books"].get(record["book_id"])
            # Check if book is still borrowed (not yet returned)
            if book and not book["available"] and book["borrowed_by"] == user_id:
                due_date = datetime.fromisoformat(record["due_date"])
                if today > due_date:
                    days_overdue = (today - due_date).days
                    fine = days_overdue * FINE_PER_DAY
                    total_fine += fine
                    overdue_books.append({
                        "book_id": record["book_id"],
                        "book_title": book["title"],
                        "days_overdue": days_overdue,
                        "fine_amount": fine
                    })
    
    return OverdueResponse(
        user_id=user_id,
        overdue_books=overdue_books,
        total_fine=total_fine
    )


# CONCURRENCY DEMONSTRATION (Runs on Startup)
@app.on_event("startup")
async def demonstrate_concurrency():
    """
    This function runs automatically when the server starts.
    It demonstrates that multiple users can access the system
    simultaneously, but only one can successfully borrow a
    specific book due to asyncio.Lock protection.
    
    This proves Part B: Multiple Users Concurrently requirement.
    """
    print("\n" + "=" * 60)
    print("PROG315 - DEMONSTRATING ASYNC CONCURRENCY")
    print("=" * 60)
    print("Simulating 3 users attempting to borrow Book 101 simultaneously...")
    print("Only ONE should succeed due to asyncio.Lock protection.\n")
    
    # Reset Book 101 for clean demonstration
    library_db["books"][101]["available"] = True
    library_db["books"][101]["borrowed_by"] = None
    library_db["books"][101]["due_date"] = None
    
    async def attempt_borrow(user_id: int, user_name: str):
        """Simulates a concurrent borrow attempt."""
        try:
            async with db_lock:
                book = library_db["books"][101]
                if book["available"]:
                    book["available"] = False
                    book["borrowed_by"] = user_id
                    book["due_date"] = (datetime.now() + timedelta(days=14)).isoformat()
                    await asyncio.sleep(0.3)  # Simulate processing time
                    print(f"✅ {user_name} (ID: {user_id}) SUCCESSFULLY borrowed '{book['title']}'")
                else:
                    print(f"❌ {user_name} (ID: {user_id}) FAILED - Book already taken by User {book['borrowed_by']}")
        except Exception as e:
            print(f"⚠️ Error for {user_name}: {e}")
    
    # Launch three concurrent requests simultaneously
    await asyncio.gather(
        attempt_borrow(405, "MOMOH KANU"),
        attempt_borrow(406, "MR. AMADU JALLOH"),
        attempt_borrow(407, "MAXIMUS KANU")
    )
    
    print("\n" + "=" * 60)
    print("CONCURRENCY DEMO COMPLETE - Server Ready")
    print("=" * 60 + "\n")



# ROOT ENDPOINT - Health Check

@app.get("/")
async def root():
    """
    Root endpoint providing API information and available endpoints.
    """
    return {
        "service": "Limkokwing University Library API",
        "course": "PROG315 - Object-Oriented Programming 2",
        "assignment": "Basic API Structure with Open-Software",
        "student": "MOMOH KANU",
        "student_id": "[905005349]",
        "semester": "SEMESTER 4 - 2026",
        "endpoints": {
            "GET /api/v1/books": "Search books by title, author, or category",
            "POST /api/v1/borrow": "Borrow a book",
            "POST /api/v1/return": "Return a book with fine calculation",
            "GET /api/v1/users/{user_id}/overdue": "Check overdue books and fines"
        },
        "http_methods_explanation": {
            "GET": "Used for retrieving/reading data (searching books, checking overdue)",
            "POST": "Used for submitting actions/transactions (borrowing, returning)"
        },
        "documentation": "/docs",
        "alternative_docs": "/redoc"
    }