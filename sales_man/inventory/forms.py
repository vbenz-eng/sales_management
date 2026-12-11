from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from .models import Inventory


ROLE_CHOICES = (
    ('seller', 'Normal seller'),
    ('admin', 'Administrator'),
)


class AccountCreationForm(UserCreationForm):
    role = forms.ChoiceField(choices=ROLE_CHOICES, initial='seller', label='Account type')

    class Meta(UserCreationForm.Meta):
        fields = ('username',)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_staff = self.cleaned_data['role'] == 'admin'
        user.is_superuser = False
        if commit:
            user.save()
        return user


class AccountUpdateForm(forms.ModelForm):
    role = forms.ChoiceField(choices=ROLE_CHOICES, label='Account type')
    password1 = forms.CharField(
        label='New password',
        required=False,
        strip=False,
        widget=forms.PasswordInput,
    )
    password2 = forms.CharField(
        label='Confirm new password',
        required=False,
        strip=False,
        widget=forms.PasswordInput,
    )

    class Meta:
        model = get_user_model()
        fields = ('username',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['role'].initial = 'admin' if self.instance.is_staff else 'seller'

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 or password2:
            if password1 != password2:
                self.add_error('password2', 'The passwords do not match.')
            elif password1:
                try:
                    validate_password(password1, self.instance)
                except ValidationError as error:
                    self.add_error('password1', error)

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_staff = self.cleaned_data['role'] == 'admin'
        if self.cleaned_data.get('password1'):
            user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user


class SellItemForm(forms.Form):
    item = forms.ModelChoiceField(
        queryset=Inventory.objects.filter(quantity__gt=0).order_by('name'),
        label='Item',
        empty_label='Select an item…',
    )
    quantity = forms.IntegerField(
        label='Quantity',
        min_value=1,
    )

    def clean(self):
        cleaned_data = super().clean()
        item = cleaned_data.get('item')
        quantity = cleaned_data.get('quantity')

        if item is not None and quantity is not None and quantity > item.quantity:
            raise forms.ValidationError(
                f'Only {item.quantity} in stock for "{item.name}" — cannot sell {quantity}.'
            )

        return cleaned_data

class InventoryForm(forms.ModelForm):
    class Meta:
        model = Inventory
        fields = ['name', 'description', 'quantity', 'price']


class DeleteStockForm(forms.Form):
    item = forms.ModelChoiceField(
        queryset=Inventory.objects.all().order_by('name'),
        label='Item',
        empty_label='Select an item…',
    )
    quantity = forms.IntegerField(
        label='Quantity to remove',
        min_value=1,
    )

    def clean(self):
        cleaned_data = super().clean()
        item = cleaned_data.get('item')
        quantity = cleaned_data.get('quantity')

        if item is not None and quantity is not None and quantity > item.quantity:
            raise forms.ValidationError(
                f'Only {item.quantity} in stock for "{item.name}" — cannot remove {quantity}.'
            )

        return cleaned_data
