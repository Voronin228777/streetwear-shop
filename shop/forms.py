from django import forms
from .models import Review, Order


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'text']
        widgets = {
            'rating': forms.Select(choices=[(i, f'{i}/5') for i in range(1, 6)]),
            'text': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Ваш отзыв...',
                'minlength': 10,
                'required': True,
            }),
        }
        labels = {
            'rating': 'Оценка',
            'text': 'Текст отзыва',
        }

    def clean_text(self):
        text = self.cleaned_data.get('text', '')
        if len(text.strip()) < 10:
            raise forms.ValidationError('Текст отзыва должен содержать минимум 10 символов.')
        if 'скрипт' in text.lower():
            raise forms.ValidationError('Текст отзыва не должен содержать запрещённое слово «скрипт».')
        return text

    def clean_rating(self):
        rating = self.cleaned_data.get('rating')
        if rating is None or rating < 1 or rating > 5:
            raise forms.ValidationError('Оценка должна быть от 1 до 5.')
        return rating

    def clean(self):
        cleaned_data = super().clean()
        text = cleaned_data.get('text', '')
        rating = cleaned_data.get('rating')
        if rating and rating < 2 and len(text.strip()) < 20:
            raise forms.ValidationError(
                'При оценке ниже 2/5 текст отзыва должен быть не короче 20 символов.'
            )
        return cleaned_data


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['quantity']
        widgets = {
            'quantity': forms.NumberInput(attrs={'min': 1, 'max': 99, 'value': 1}),
        }
        labels = {
            'quantity': 'Количество',
        }

    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')
        if quantity is None or quantity < 1:
            raise forms.ValidationError('Количество должно быть не меньше 1.')
        if quantity > 99:
            raise forms.ValidationError('Количество не должно превышать 99.')
        return quantity