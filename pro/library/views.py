from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.utils import timezone
from .models import Book, Profile
from .forms import ReaderSignUpForm
from datetime import date, timedelta
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .forms import BookForm
from django.contrib.auth.decorators import user_passes_test

def is_librarian(user):
    return hasattr(user, 'profile') and user.profile.is_librarian

def signup(request):
    if request.method == 'POST':
        form = ReaderSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # default Profile already created by signal
            login(request, user)
            return redirect('book_list')
    else:
        form = ReaderSignUpForm()
    return render(request, 'library/signup.html', {'form': form})

def book_list(request):
    books = Book.objects.all()
    return render(request, 'library/book_list.html', {'books': books})

def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    return render(request, 'library/book_detail.html', {'book': book})

@login_required
def borrow_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    # Prevent non-registered borrowing (login_required handles it)
    # Lock the row to avoid race conditions
    from django.db import transaction
    try:
        with transaction.atomic():
            book_for_update = Book.objects.select_for_update().get(pk=book.pk)
            if not book_for_update.is_available:
                # book already borrowed
                return render(request, 'library/borrow_failed.html', {'reason': 'Book already borrowed.'})
            # mark as borrowed
            book_for_update.status = Book.STATUS_BORROWED
            book_for_update.borrower = request.user
            book_for_update.borrowed_at = timezone.now()
            # example: due in 14 days
            book_for_update.due_date = date.today() + timedelta(days=14)
            book_for_update.save()
    except Book.DoesNotExist:
        return redirect('book_list')
    return redirect('book_detail', pk=book.pk)

@login_required
def return_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.borrower != request.user and not is_librarian(request.user):
        # Only borrower or librarian can return
        return render(request, 'library/borrow_failed.html', {'reason': 'You cannot return this book.'})
    # free the book
    book.status = Book.STATUS_AVAILABLE
    book.borrower = None
    book.borrowed_at = None
    book.due_date = None
    book.save()
    return redirect('book_detail', pk=pk)

@user_passes_test(is_librarian)
def librarian_dashboard(request):
    # librarian sees all borrowed books and users
    borrowed_books = Book.objects.filter(status=Book.STATUS_BORROWED).select_related('borrower')
    return render(request, 'library/librarian_dashboard.html', {'borrowed_books': borrowed_books})

def login_user(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("book_list")
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "library/login.html")

def logout_user(request):
    logout(request)
    return redirect("login")

from .forms import BookForm  # make sure you have a BookForm

@user_passes_test(is_librarian)  # only librarians can add books
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('book_list')
    else:
        form = BookForm()
    return render(request, 'library/add_book.html', {'form': form})


@user_passes_test(is_librarian)
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Book added successfully!")
            return redirect('librarian_dashboard')
    else:
        form = BookForm()
    return render(request, 'library/add_book.html', {'form': form})

