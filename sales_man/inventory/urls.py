from django.urls import include, path
from .views import (
    index,
    InventoryListView,
    user_management,
    edit_user,
    delete_user,
    edit_inventory_item,
)
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'inventory', InventoryListView, basename='inventory')  

urlpatterns =[
    path('', index, name='index'),
    path('users/', user_management, name='user_management'),
    path('users/<int:user_id>/edit/', edit_user, name='edit_user'),
    path('users/<int:user_id>/delete/', delete_user, name='delete_user'),
    path('inventory/<int:item_id>/edit/', edit_inventory_item, name='edit_inventory_item'),
    path('api/', include(router.urls)),
]
