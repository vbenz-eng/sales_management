from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, render, redirect
from .models import Inventory, Sale, SaleItem
from .serializers import InventorySerializer
from .forms import (
    AccountCreationForm,
    AccountUpdateForm,
    InventoryForm,
    DeleteStockForm,
    SellItemForm,
)
from rest_framework import viewsets
from rest_framework.permissions import BasePermission, SAFE_METHODS
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST


def _require_staff(request):
    if not request.user.is_staff:
        raise PermissionDenied


@login_required
def user_management(request):
    _require_staff(request)

    form = AccountCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Account created successfully.')
        return redirect('user_management')

    users = get_user_model().objects.order_by('username')
    return render(request, 'inventory/user_management.html', {
        'form': form,
        'users': users,
    })


@login_required
def edit_user(request, user_id):
    _require_staff(request)
    user = get_object_or_404(get_user_model(), pk=user_id)
    if user.pk == request.user.pk or user.is_superuser:
        raise PermissionDenied

    form = AccountUpdateForm(request.POST or None, instance=user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Account updated successfully.')
        return redirect('user_management')

    return render(request, 'inventory/edit_user.html', {
        'form': form,
        'account': user,
    })


@login_required
@require_POST
def delete_user(request, user_id):
    _require_staff(request)
    user = get_object_or_404(get_user_model(), pk=user_id)
    if user.pk == request.user.pk or user.is_superuser:
        raise PermissionDenied

    username = user.username
    user.delete()
    messages.success(request, f'Account "{username}" deleted.')
    return redirect('user_management')


@login_required
def edit_inventory_item(request, item_id):
    _require_staff(request)
    item = get_object_or_404(Inventory, pk=item_id)
    form = InventoryForm(request.POST or None, instance=item)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Stock details updated successfully.')
        return redirect('index')

    return render(request, 'inventory/edit_inventory_item.html', {
        'form': form,
        'item': item,
    })


def _get_cart(request):
    """Cart is stored in the session as {inventory_id (str): quantity (int)}."""
    return request.session.setdefault('cart', {})


def _cart_lines(cart):
    """Resolve the raw session cart into display-ready rows, dropping any
    entries whose inventory item no longer exists."""
    lines = []
    total = Decimal('0')
    valid_cart = {}

    for item_id, quantity in cart.items():
        try:
            item = Inventory.objects.get(pk=item_id)
        except Inventory.DoesNotExist:
            continue
        subtotal = item.price * quantity
        lines.append({'item': item, 'quantity': quantity, 'subtotal': subtotal})
        total += subtotal
        valid_cart[item_id] = quantity

    return lines, total, valid_cart


@login_required
def index(request):
    add_form = InventoryForm()
    delete_form = DeleteStockForm()
    sell_form = SellItemForm()

    cart = _get_cart(request)

    if request.method == 'POST':
        form_type = request.POST.get('form_type')

        if form_type == 'add':
            _require_staff(request)
            add_form = InventoryForm(request.POST)
            if add_form.is_valid():
                add_form.save()
                return redirect('index')

        elif form_type == 'delete':
            _require_staff(request)
            delete_form = DeleteStockForm(request.POST)
            if delete_form.is_valid():
                item = delete_form.cleaned_data['item']
                quantity = delete_form.cleaned_data['quantity']

                if quantity >= item.quantity:
                    item.delete()
                else:
                    item.quantity -= quantity
                    item.save()

                return redirect('index')

        elif form_type == 'sell_add':
            sell_form = SellItemForm(request.POST)
            if sell_form.is_valid():
                item = sell_form.cleaned_data['item']
                quantity = sell_form.cleaned_data['quantity']

                already_in_cart = cart.get(str(item.pk), 0)
                if already_in_cart + quantity > item.quantity:
                    sell_form.add_error(
                        'quantity',
                        f'Only {item.quantity - already_in_cart} more "{item.name}" '
                        f'available (some is already in this sale).',
                    )
                else:
                    cart[str(item.pk)] = already_in_cart + quantity
                    request.session.modified = True
                    return redirect('index')

        elif form_type == 'sell_remove':
            item_id = request.POST.get('item_id')
            if item_id in cart:
                del cart[item_id]
                request.session.modified = True
            return redirect('index')

        elif form_type == 'sell_checkout':
            lines, total, valid_cart = _cart_lines(cart)
            if lines:
                sale = Sale.objects.create()
                for line in lines:
                    item = line['item']
                    quantity = line['quantity']

                    if quantity > item.quantity:
                        # Stock changed since it was added to the cart.
                        quantity = item.quantity
                    if quantity <= 0:
                        continue

                    SaleItem.objects.create(
                        sale=sale,
                        inventory_item=item,
                        quantity=quantity,
                        unit_price=item.price,
                    )
                    item.quantity -= quantity
                    item.save()

                request.session['cart'] = {}
                request.session.modified = True
            return redirect('index')

    cart_lines, cart_total, valid_cart = _cart_lines(cart)
    if valid_cart != cart:
        request.session['cart'] = valid_cart
        request.session.modified = True

    inventory = Inventory.objects.all().order_by('-created_at')
    serializer = InventorySerializer(inventory, many=True)
    sell_items = [
        {
            'item': item,
            'cart_quantity': cart.get(str(item.pk), 0),
        }
        for item in Inventory.objects.order_by('name')
    ]

    sales_history = (
        Sale.objects
        .all()
        .order_by('-created_at')
        .prefetch_related('items', 'items__inventory_item')
    )

    return render(request, 'inventory/index.html', {
        'inventory': serializer.data,
        'sell_items': sell_items,
        'form': add_form,
        'delete_form': delete_form,
        'sell_form': sell_form,
        'cart_lines': cart_lines,
        'cart_total': cart_total,
        'sales_history': sales_history,
    })


class IsStaffOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.method in SAFE_METHODS or request.user.is_staff)
        )


class InventoryListView(viewsets.ModelViewSet):
    queryset = Inventory.objects.all().order_by('created_at')
    serializer_class = InventorySerializer
    permission_classes = [IsStaffOrReadOnly]
