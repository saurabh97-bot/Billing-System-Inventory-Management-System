from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, SystemSetting, Sale, SalesItem
from django.db import IntegrityError
from django.contrib import messages

from django.http import JsonResponse
from django.contrib.auth.decorators import login_required

import json
from django.db import transaction
from decimal import Decimal
import uuid # For generating unique transaction codes

from django.db.models import Count, Value
from django.db.models.functions import Concat

# Create your views here.

def Homepage(request):
    return render(request,'homepage.html')

def category_list(request):
    if request.method == "POST":
        # Check if we are updating or creating
        cat_id = request.POST.get('category_id')
        name = request.POST.get('name')
        description = request.POST.get('description')
        status = request.POST.get('status')

        if cat_id: # Update existing
            category = get_object_or_404(Category, id=cat_id)
            category.name = name
            category.description = description
            category.status = status
            category.save()
        else: # Create new
            Category.objects.create(name=name, description=description, status=status)
        
        return redirect('category_list')

    # GET request: Fetch all data from the database
    categories = Category.objects.all().order_by('-id')
    return render(request, 'CategoryList.html', {'categories': categories})

def delete_category(request, pk):
    # Retrieve the category or return 404 if not found
    category = get_object_or_404(Category, id=pk)
    
    if request.method == "POST":
        category.delete()
        # Redirect back to the category list page after deletion
        return redirect('category_list')
        
    # Optional: If you want a confirmation page for GET requests
    return redirect('category_list')


def product_list(request):
    if request.method == "POST":
        product_id = request.POST.get('product_id') # Hidden field from your modal
        code = request.POST.get('code')
        
        try:
            if product_id:
                # UPDATE EXISTING: Fetch the product by ID
                product = get_object_or_404(Product, id=product_id)
                product.code = code
                product.category_id = request.POST.get('category')
                product.name = request.POST.get('name')
                product.description = request.POST.get('description')
                product.price = request.POST.get('price')
                product.status = request.POST.get('status')
                product.save()
            else:
                # CREATE NEW: Only if no product_id is present
                Product.objects.create(
                    code=code,
                    category_id=request.POST.get('category'),
                    name=request.POST.get('name'),
                    description=request.POST.get('description'),
                    price=request.POST.get('price'),
                    status=request.POST.get('status')
                )
            return redirect('product_list')
            
        except IntegrityError:
            # Handle the case where the user enters a code that already exists elsewhere
            messages.error(request, f"The product code '{code}' is already in use.")
            return redirect('product_list')

    # GET logic
    products = Product.objects.all().select_related('category').order_by('-id')
    categories = Category.objects.filter(status='Active')
    return render(request, 'ProductList.html', {'products': products, 'categories': categories})


def delete_product(request, pk):
    """
    Deletes a product and redirects back to the product list.
    'pk' is the Primary Key (ID) of the product.
    """
    if request.method == "POST":
        # Look for the product; if it doesn't exist, return a 404 error
        product = get_object_or_404(Product, id=pk)
        
        # Delete the record from the database
        product.delete()
        
    # Redirect back to the main product list page
    return redirect('product_list')


import uuid

def generate_unique_code():
    """Generates a unique 8-character transaction code."""
    return str(uuid.uuid4()).upper()[:8]

def POS(request):
    if request.method == "POST":
        cart_data = json.loads(request.POST.get('cart_data'))
        grand_total = request.POST.get('grand_total')
        tax_perc = request.POST.get('tax_percentage')
        
        with transaction.atomic():
            # Create the main Sale record
            sale = Sale.objects.create(
                transaction_code=generate_unique_code(), # your helper function
                grand_total=grand_total,
                tax_percentage=tax_perc,
                # ... other fields
            )
            # Create individual items
            for item in cart_data:
                product = Product.objects.get(id=item['id'])
                SalesItem.objects.create(
                    sale=sale,
                    product=product,
                    quantity=item['qty'],
                    price_at_sale=item['price'],
                    total_amount=item['total']
                )
        return JsonResponse({"status": "success"})

    products = Product.objects.filter(status='Active')
    return render(request, 'POS.html', {'products': products})


def Sales(request):
    """
    Fetches sales records, annotated with item counts and 
    formatted tax strings as seen in the image.
    """
    
    # 1. Fetch sales and annotate with the number of items related to each sale
    sales_qs = Sale.objects.annotate(item_count=Count('items'))
    
    sales_data = []
    
    # 2. Iterate through records to build custom formatted strings 
    # to match the UI precisely.
    for sale in sales_qs.order_by('-date_created'):
        
        # UI format: "(12.0%) 83.40"
        tax_formatted = f"({sale.tax_percentage}%) {sale.tax_amount}"
        
        data = {
            'sale_instance': sale,
            'tax_ui_display': tax_formatted, # Pre-formatted string
            # The count annotated from the queryset
            'item_count': sale.item_count or 1, 
        }
        sales_data.append(data)
    
    context = {
        'sales': sales_data,
        # The image shows "2026" as the current year
        'current_year': 2026, 
    }
    
    return render(request, 'Sales.html', context)


from django.http import JsonResponse

def get_sale_details(request, sale_id):
    sale = get_object_or_404(Sale, id=sale_id)
    items = sale.items.all()
    
    item_list = []
    for item in items:
        # We combine code and name for the receipt display
        display_name = f"{item.product.code} - {item.product.name}"
        item_list.append({
            'full_name': display_name,
            'unit_price': str(item.price_at_sale),
            'qty': item.quantity,
            'total': str(item.total_amount)
        })
        
    return JsonResponse({
        'transaction_code': sale.transaction_code,
        'date': sale.date_created.strftime('%b %d, %Y'),
        'tax_rate': str(sale.tax_percentage),
        'tax_amount': str(sale.tax_amount),
        'grand_total': str(sale.grand_total),
        'tendered': str(getattr(sale, 'amount_tendered', 0)), # Ensure this field exists in your model
        'change': str(getattr(sale, 'amount_change', 0)),
        'items': item_list
    })