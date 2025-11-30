from django.contrib import admin
from django.urls import path
from library import views   # your app

urlpatterns = [
    path('admin/', admin.site.urls),

    # Auth Routes
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),

    # Signup
    path('signup/', views.signup, name='signup'),

    # Book system
    path('', views.book_list, name='book_list'),
    path('book/<int:pk>/', views.book_detail, name='book_detail'),
    path('book/<int:pk>/borrow/', views.borrow_book, name='borrow_book'),
    path('book/<int:pk>/return/', views.return_book, name='return_book'),

    # Librarian Dashboard
    path('librarian/', views.librarian_dashboard, name='librarian_dashboard'),

    # Add Book (only for librarians)
    path('add-book/', views.add_book, name='add_book'),

    # Librarian add book page
    path('librarian/add-book/', views.add_book, name='add_book'),

]
