# library_logic.py
#white box testing target function for task 2

def evaluate_student_borrowing(issued_books, max_limit=3):
    """
    WHITE-BOX TESTING TARGET FUNCTION (TASK 2):
    Checks a student's currently issued books, calculates overdue fines,
    and determines if the student is eligible to borrow more books.
    
    Parameters:
    - issued_books: list of dicts, e.g. [{'title': 'Clean Code', 'days_overdue': 4, 'returned': False}]
    - max_limit: maximum active books allowed per student (default = 3)
    """
    if not issued_books:
        return {"active_count": 0, "total_fine": 0, "can_borrow": True, "status_msg": "Clear Record"}

    active_count = 0
    total_fine = 0

    for book in issued_books:
        if book.get("returned", False):
            continue

        active_count += 1
        days_overdue = book.get("days_overdue", 0)

        if days_overdue > 0:
            if days_overdue <= 5:
                total_fine += days_overdue * 50   # Rs. 50 per day for first 5 days
            else:
                total_fine += (5 * 50) + ((days_overdue - 5) * 100)  # Rs. 100/day after 5 days

    if active_count >= max_limit or total_fine > 500:
        can_borrow = False
        status_msg = "Borrowing Blocked (Limit or Fine Exceeded)"
    else:
        can_borrow = True
        status_msg = "Eligible to Borrow"

    return {
        "active_count": active_count,
        "total_fine": total_fine,
        "can_borrow": can_borrow,
        "status_msg": status_msg
    }