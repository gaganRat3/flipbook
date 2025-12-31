import os
import fitz  # PyMuPDF
from PIL import Image
from django.conf import settings
from io import BytesIO
import multiprocessing
from concurrent.futures import ThreadPoolExecutor, as_completed


def convert_single_page(args):
    """Convert a single PDF page to JPEG (faster than PNG)"""
    pdf_path, page_num, output_dir = args
    
    try:
        # Open PDF
        pdf_document = fitz.open(pdf_path)
        page = pdf_document[page_num]
        
        # Render at 1.2x zoom (good balance)
        mat = fitz.Matrix(1.2, 1.2)
        pix = page.get_pixmap(matrix=mat)
        
        # Save as JPEG (50% smaller than PNG, much faster)
        image_filename = f"page_{page_num + 1}.jpg"
        image_path = os.path.join(output_dir, image_filename)
        
        # Use PIL for JPEG optimization
        img_data = BytesIO(pix.tobytes())
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        img.save(image_path, format='JPEG', quality=75, optimize=True)
        
        pdf_document.close()
        return image_path
    except Exception as e:
        print(f"Error processing page {page_num}: {e}")
        return None


def convert_pdf_to_images(pdf_file, output_dir):
    """
    Convert PDF pages to JPEG images using parallel processing (FAST!)
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Save uploaded file temporarily
    temp_pdf_path = os.path.join(output_dir, 'temp.pdf')
    with open(temp_pdf_path, 'wb') as f:
        f.write(pdf_file.read())
    
    # Get total pages
    pdf_document = fitz.open(temp_pdf_path)
    total_pages = pdf_document.page_count
    pdf_document.close()
    
    # Prepare arguments for parallel processing
    args_list = [(temp_pdf_path, page_num, output_dir) for page_num in range(total_pages)]
    
    image_paths = [None] * total_pages  # Pre-allocate for correct ordering
    
    # Use ThreadPoolExecutor for parallel conversion (4-8 workers)
    max_workers = min(multiprocessing.cpu_count(), 4)  # Max 4 workers
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(convert_single_page, args): args[1] for args in args_list}
        
        for future in as_completed(futures):
            page_num = futures[future]
            result = future.result()
            if result:
                image_paths[page_num] = result
    
    # Remove None entries and keep order
    image_paths = [p for p in image_paths if p is not None]
    
    # Clean up temp PDF
    try:
        os.remove(temp_pdf_path)
    except:
        pass
    
    return image_paths


def process_pdf_upload(pdf_file, flipbook):
    """
    Process a PDF upload and create flipbook pages from it
    """
    # Create a directory for this flipbook's images
    flipbook_dir = os.path.join(settings.MEDIA_ROOT, 'flipbooks', str(flipbook.id))
    os.makedirs(flipbook_dir, exist_ok=True)
    
    # Convert PDF to images
    image_paths = convert_pdf_to_images(pdf_file, flipbook_dir)
    
    # Create flipbook pages from the images
    from .models import FlipbookPage
    
    for i, image_path in enumerate(image_paths):
        # Get relative path for Django storage
        relative_path = os.path.relpath(image_path, settings.MEDIA_ROOT)
        
        # Create a new page
        page = FlipbookPage.objects.create(
            flipbook=flipbook,
            page_number=i + 1,
            image=relative_path,
            title=f"Page {i + 1}"
        )
    
    return len(image_paths)