from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.http import JsonResponse, HttpResponse, FileResponse
from django.views.decorators.http import require_POST
from django.views.generic import ListView, DetailView
from django.views.generic.edit import CreateView, UpdateView
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.core.files.storage import default_storage
from django.conf import settings
from django.views.decorators.clickjacking import xframe_options_exempt
import os
import uuid
from .models import Flipbook, FlipbookPage, FlipbookSettings, SharedFlipbook, PDFDocument, PDFBookmark
from .forms import FlipbookForm, FlipbookPageForm
from .pdf_utils import process_pdf_upload
import mimetypes
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login


class FlipbookListView(ListView):
    model = Flipbook
    template_name = 'flipbooks/flipbook_list.html'
    context_object_name = 'flipbooks'
    
    def get_queryset(self):
        if self.request.user.is_authenticated:
            return Flipbook.objects.filter(owner=self.request.user)
        else:
            return Flipbook.objects.none()


class FlipbookDetailView(DetailView):
    model = Flipbook
    template_name = 'flipbooks/flipbook_detail.html'
    context_object_name = 'flipbook'
    
    def get_object(self):
        return get_object_or_404(Flipbook, pk=self.kwargs['pk'])


@login_required
def create_flipbook(request):
    if request.method == 'POST':
        form = FlipbookForm(request.POST, request.FILES)
        if form.is_valid():
            flipbook = form.save(commit=False)
            flipbook.owner = request.user
            flipbook.save()
            
            # Create default settings
            FlipbookSettings.objects.create(flipbook=flipbook)
            
            messages.success(request, 'Flipbook created successfully!')
            return redirect('flipbook_detail', pk=flipbook.pk)
    else:
        form = FlipbookForm()
    
    return render(request, 'flipbooks/create_flipbook.html', {'form': form})


@login_required
def edit_flipbook(request, pk):
    flipbook = get_object_or_404(Flipbook, pk=pk, owner=request.user)
    
    if request.method == 'POST':
        form = FlipbookForm(request.POST, request.FILES, instance=flipbook)
        if form.is_valid():
            form.save()
            messages.success(request, 'Flipbook updated successfully!')
            return redirect('flipbook_detail', pk=flipbook.pk)
    else:
        form = FlipbookForm(instance=flipbook)
    
    return render(request, 'flipbooks/edit_flipbook.html', {
        'form': form,
        'flipbook': flipbook
    })


@login_required
def delete_flipbook(request, pk):
    flipbook = get_object_or_404(Flipbook, pk=pk, owner=request.user)
    
    if request.method == 'POST':
        flipbook.delete()
        messages.success(request, 'Flipbook deleted successfully!')
        return redirect('flipbook_list')
    
    return render(request, 'flipbooks/delete_flipbook.html', {'flipbook': flipbook})


@login_required
def add_page(request, flipbook_pk):
    flipbook = get_object_or_404(Flipbook, pk=flipbook_pk, owner=request.user)
    
    if request.method == 'POST':
        form = FlipbookPageForm(request.POST, request.FILES)
        if form.is_valid():
            page = form.save(commit=False)
            page.flipbook = flipbook
            # Set page number to be the next available number
            page.page_number = flipbook.pages.count() + 1
            page.save()
            messages.success(request, 'Page added successfully!')
            return redirect('flipbook_detail', pk=flipbook.pk)
    else:
        form = FlipbookPageForm()
    
    return render(request, 'flipbooks/add_page.html', {
        'form': form,
        'flipbook': flipbook
    })


@login_required
def edit_page(request, page_pk):
    page = get_object_or_404(FlipbookPage, pk=page_pk, flipbook__owner=request.user)
    
    if request.method == 'POST':
        form = FlipbookPageForm(request.POST, request.FILES, instance=page)
        if form.is_valid():
            form.save()
            messages.success(request, 'Page updated successfully!')
            return redirect('flipbook_detail', pk=page.flipbook.pk)
    else:
        form = FlipbookPageForm(instance=page)
    
    return render(request, 'flipbooks/edit_page.html', {
        'form': form,
        'page': page,
        'flipbook': page.flipbook
    })


@login_required
def delete_page(request, page_pk):
    page = get_object_or_404(FlipbookPage, pk=page_pk, flipbook__owner=request.user)
    
    if request.method == 'POST':
        page.delete()
        messages.success(request, 'Page deleted successfully!')
        return redirect('flipbook_detail', pk=page.flipbook.pk)
    
    return render(request, 'flipbooks/delete_page.html', {'page': page})


@login_required
def flipbook_settings(request, flipbook_pk):
    flipbook = get_object_or_404(Flipbook, pk=flipbook_pk, owner=request.user)
    settings, created = FlipbookSettings.objects.get_or_create(flipbook=flipbook)
    
    if request.method == 'POST':
        settings.page_turn_effect = request.POST.get('page_turn_effect', 'flip')
        settings.background_color = request.POST.get('background_color', '#ffffff')
        settings.enable_download = request.POST.get('enable_download') == 'on'
        settings.enable_sharing = request.POST.get('enable_sharing') == 'on'
        settings.show_navigation = request.POST.get('show_navigation') == 'on'
        settings.auto_flip = request.POST.get('auto_flip') == 'on'
        settings.auto_flip_interval = int(request.POST.get('auto_flip_interval', 5))
        settings.save()
        
        messages.success(request, 'Settings updated successfully!')
        return redirect('flipbook_settings', flipbook_pk=flipbook.pk)
    
    return render(request, 'flipbooks/settings.html', {
        'flipbook': flipbook,
        'settings': settings
    })


def view_flipbook(request, share_token=None):
    if share_token:
        shared_flipbook = get_object_or_404(SharedFlipbook, share_token=share_token)
        flipbook = shared_flipbook.flipbook
        # Increment view count
        shared_flipbook.view_count += 1
        shared_flipbook.save()
    else:
        # For logged in users viewing their own flipbooks
        if not request.user.is_authenticated:
            return redirect('login')
        flipbook = get_object_or_404(Flipbook, pk=request.GET.get('id'), owner=request.user)
    
    return render(request, 'flipbooks/viewer.html', {
        'flipbook': flipbook,
        'pages': flipbook.pages.all().order_by('page_number')
    })


@login_required
@require_POST
def create_share_link(request, flipbook_pk):
    flipbook = get_object_or_404(Flipbook, pk=flipbook_pk, owner=request.user)
    
    # Generate a unique share token
    share_token = str(uuid.uuid4())
    
    # Check if a share link already exists
    shared_flipbook, created = SharedFlipbook.objects.get_or_create(
        flipbook=flipbook,
        defaults={'share_token': share_token}
    )
    
    if not created:
        # Update the existing token
        shared_flipbook.share_token = share_token
        shared_flipbook.save()
    
    share_url = request.build_absolute_uri(
        reverse('public_flipbook', kwargs={'share_token': share_token})
    )
    
    return JsonResponse({'share_url': share_url})


def public_flipbook(request, share_token):
    shared_flipbook = get_object_or_404(SharedFlipbook, share_token=share_token)
    flipbook = shared_flipbook.flipbook
    
    # Check if it's a public flipbook or has a valid share token
    if not flipbook.is_public and shared_flipbook.share_token != share_token:
        return redirect('login')
    
    # Increment view count
    shared_flipbook.view_count += 1
    shared_flipbook.save()
    
    return render(request, 'flipbooks/public_viewer.html', {
        'flipbook': flipbook,
        'pages': flipbook.pages.all().order_by('page_number')
    })


@login_required
def upload_pdf(request, flipbook_pk):
    flipbook = get_object_or_404(Flipbook, pk=flipbook_pk, owner=request.user)
    
    if request.method == 'POST' and request.FILES.get('pdf_file'):
        pdf_file = request.FILES['pdf_file']
        
        # Check if the uploaded file is a PDF
        file_type, _ = mimetypes.guess_type(pdf_file.name)
        if file_type != 'application/pdf':
            messages.error(request, 'Please upload a valid PDF file.')
            return redirect('flipbook_detail', pk=flipbook.pk)
        
        try:
            # Process the PDF and create pages
            page_count = process_pdf_upload(pdf_file, flipbook)
            messages.success(request, f'Successfully converted PDF to {page_count} pages!')
        except Exception as e:
            messages.error(request, f'Error processing PDF: {str(e)}')
        
        return redirect('flipbook_detail', pk=flipbook.pk)
    
    return redirect('flipbook_detail', pk=flipbook.pk)


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('flipbook_list')
    else:
        form = UserCreationForm()
    
    return render(request, 'registration/register.html', {'form': form})


class PDFListView(ListView):
    model = PDFDocument
    template_name = 'flipbooks/pdf_list.html'
    context_object_name = 'pdfs'
    
    def get_queryset(self):
        return PDFDocument.objects.filter(is_public=True)


class PDFDetailView(DetailView):
    model = PDFDocument
    template_name = 'flipbooks/pdf_viewer.html'
    context_object_name = 'pdf_doc'
    
    def get_object(self):
        return get_object_or_404(PDFDocument, pk=self.kwargs['pk'])


@xframe_options_exempt
def serve_pdf(request, pdf_id):
    """Serve PDF file with proper headers to allow embedding"""
    pdf_doc = get_object_or_404(PDFDocument, pk=pdf_id)
    
    if pdf_doc.pdf_file:
        file_path = pdf_doc.pdf_file.path
        if os.path.exists(file_path):
            response = FileResponse(open(file_path, 'rb'), content_type='application/pdf')
            response['Content-Disposition'] = f'inline; filename="{pdf_doc.pdf_file.name}"'
            return response
    
    return HttpResponse('PDF not found', status=404)


def view_pdf_flipbook(request, pk):
    """View PDF as an interactive flipbook with page animations"""
    pdf_doc = get_object_or_404(PDFDocument, pk=pk)
    
    if not pdf_doc.pdf_file:
        return render(request, 'flipbooks/pdf_viewer_error.html', {'error': 'PDF file not found'})
    
    # Create a persistent flipbook directory (caching)
    flipbook_dir = os.path.join(settings.MEDIA_ROOT, 'flipbooks', f'pdf_{pdf_doc.id}')
    
    try:
        # Check if pages already exist (use cache)
        if os.path.exists(flipbook_dir) and len(os.listdir(flipbook_dir)) > 0:
            # Use cached images
            image_files = sorted([f for f in os.listdir(flipbook_dir) if f.endswith('.jpg')])
            image_paths = [os.path.join(flipbook_dir, f) for f in image_files]
        else:
            # Convert PDF to images (only if not cached)
            os.makedirs(flipbook_dir, exist_ok=True)
            from .pdf_utils import convert_pdf_to_images
            image_paths = convert_pdf_to_images(pdf_doc.pdf_file, flipbook_dir)
        
        # Create relative paths for template
        pages = []
        for i, image_path in enumerate(image_paths):
            relative_path = os.path.relpath(image_path, settings.MEDIA_ROOT)
            pages.append({
                'page_num': i + 1,
                'image_url': f'{settings.MEDIA_URL}{relative_path}'
            })
        
        # Get bookmarked pages
        bookmarks = PDFBookmark.objects.filter(pdf_document=pdf_doc).values_list('page_number', flat=True)
        
        return render(request, 'flipbooks/pdf_flipbook_viewer.html', {
            'pdf_doc': pdf_doc,
            'pages': pages,
            'total_pages': len(pages),
            'bookmarks': list(bookmarks)
        })
    except Exception as e:
        return render(request, 'flipbooks/pdf_viewer_error.html', {'error': str(e)})


@require_POST
def toggle_bookmark(request, pdf_id, page_num):
    """Toggle bookmark for a specific page"""
    pdf_doc = get_object_or_404(PDFDocument, pk=pdf_id)
    
    try:
        bookmark = PDFBookmark.objects.get(pdf_document=pdf_doc, page_number=page_num)
        bookmark.delete()
        is_bookmarked = False
    except PDFBookmark.DoesNotExist:
        PDFBookmark.objects.create(pdf_document=pdf_doc, page_number=page_num)
        is_bookmarked = True
    
    return JsonResponse({
        'success': True,
        'is_bookmarked': is_bookmarked,
        'page_number': page_num
    })


def get_bookmarks(request, pdf_id):
    """Get all bookmarks for a PDF"""
    pdf_doc = get_object_or_404(PDFDocument, pk=pdf_id)
    bookmarks = PDFBookmark.objects.filter(pdf_document=pdf_doc).values_list('page_number', flat=True)
    
    return JsonResponse({
        'bookmarks': list(bookmarks)
    })


def view_bookmarks(request, pdf_id):
    """View all bookmarked pages for a PDF with preview"""
    pdf_doc = get_object_or_404(PDFDocument, pk=pdf_id)
    
    # Get all bookmarks
    bookmarks = PDFBookmark.objects.filter(pdf_document=pdf_doc).order_by('page_number')
    
    # Get the images for bookmarked pages if they exist
    flipbook_dir = os.path.join(settings.MEDIA_ROOT, 'temp_flipbooks', str(pdf_doc.id))
    
    bookmarked_pages = []
    if os.path.exists(flipbook_dir):
        try:
            from .pdf_utils import convert_pdf_to_images
            # If we need to regenerate images
            image_files = sorted([f for f in os.listdir(flipbook_dir) if f.endswith('.png')])
            
            for bookmark in bookmarks:
                page_num = bookmark.page_number
                if page_num <= len(image_files):
                    image_file = image_files[page_num - 1]
                    image_path = os.path.join(flipbook_dir, image_file)
                    relative_path = os.path.relpath(image_path, settings.MEDIA_ROOT)
                    bookmarked_pages.append({
                        'page_num': page_num,
                        'image_url': f'{settings.MEDIA_URL}{relative_path}',
                        'bookmark': bookmark
                    })
        except Exception as e:
            pass
    
    # Fallback if images don't exist
    if not bookmarked_pages:
        for bookmark in bookmarks:
            bookmarked_pages.append({
                'page_num': bookmark.page_number,
                'image_url': None,
                'bookmark': bookmark
            })
    
    return render(request, 'flipbooks/view_bookmarks.html', {
        'pdf_doc': pdf_doc,
        'bookmarked_pages': bookmarked_pages,
        'total_bookmarks': len(bookmarked_pages)
    })