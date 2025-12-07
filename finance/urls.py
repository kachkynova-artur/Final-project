from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'), 

     path('dashboard/', views.dashboard, name='dashboard'),

    path('register/', views.register, name='register'),
    

    # Категории
    path('categories/', views.CategoryList.as_view(), name='category_list'),
    path('categories/create/', views.CategoryCreate.as_view(), name='category_create'),
    path('categories/<int:pk>/update/', views.CategoryUpdate.as_view(), name='category_update'),
    path('categories/<int:pk>/delete/', views.CategoryDelete.as_view(), name='category_delete'),

    # Транзакции
    path('transactions/', views.TransactionList.as_view(), name='transaction_list'),
    path('transactions/create/', views.TransactionCreate.as_view(), name='transaction_create'),
    path('transactions/<int:pk>/update/', views.TransactionUpdate.as_view(), name='transaction_update'),
    path('transactions/<int:pk>/delete/', views.TransactionDelete.as_view(), name='transaction_delete'),

    # Экспорт
    path('transactions/export/csv/', views.export_transactions_csv, name='transactions_export_csv'),
    path('transactions/export/pdf/', views.export_transactions_pdf, name='transactions_export_pdf'),
]
