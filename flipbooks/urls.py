from django.urls import path
from . import views

urlpatterns = [
    path('', views.PDFListView.as_view(), name='pdf_list'),
    path('flipbooks/', views.FlipbookListView.as_view(), name='flipbook_list'),
    path('create/', views.create_flipbook, name='create_flipbook'),
    path('<int:pk>/', views.FlipbookDetailView.as_view(), name='flipbook_detail'),
    path('<int:pk>/edit/', views.edit_flipbook, name='edit_flipbook'),
    path('<int:pk>/delete/', views.delete_flipbook, name='delete_flipbook'),
    path('<int:flipbook_pk>/add-page/', views.add_page, name='add_page'),
    path('<int:flipbook_pk>/upload-pdf/', views.upload_pdf, name='upload_pdf'),
    path('page/<int:page_pk>/edit/', views.edit_page, name='edit_page'),
    path('page/<int:page_pk>/delete/', views.delete_page, name='delete_page'),
    path('<int:flipbook_pk>/settings/', views.flipbook_settings, name='flipbook_settings'),
    path('<int:flipbook_pk>/share/', views.create_share_link, name='create_share_link'),
    path('view/', views.view_flipbook, name='view_flipbook'),
    path('share/<str:share_token>/', views.public_flipbook, name='public_flipbook'),
    path('pdf/<int:pk>/', views.view_pdf_flipbook, name='pdf_viewer'),
    path('pdf-serve/<int:pdf_id>/', views.serve_pdf, name='serve_pdf'),
    # Bookmark APIs
    path('pdf/<int:pdf_id>/bookmark/<int:page_num>/', views.toggle_bookmark, name='toggle_bookmark'),
    path('pdf/<int:pdf_id>/bookmarks/', views.get_bookmarks, name='get_bookmarks'),
    path('pdf/<int:pdf_id>/view-bookmarks/', views.view_bookmarks, name='view_bookmarks'),
]