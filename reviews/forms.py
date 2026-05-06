from django import forms
from .models import Review, ReviewReply


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = [
            'rating', 'comment',
            'cleanliness_rating', 'communication_rating',
            'value_rating', 'accuracy_rating'
        ]
        widgets = {
            'rating': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '5',
                'required': 'required'
            }),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': '4',
                'required': 'required'
            }),
            'cleanliness_rating': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '5'
            }),
            'communication_rating': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '5'
            }),
            'value_rating': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '5'
            }),
            'accuracy_rating': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '5'
            }),
        }
        labels = {
            'rating': '總體評分',
            'comment': '評價內容',
            'cleanliness_rating': '清潔度評分',
            'communication_rating': '溝通評分',
            'value_rating': '性價比評分',
            'accuracy_rating': '準確度評分',
        }


class ReviewReplyForm(forms.ModelForm):
    class Meta:
        model = ReviewReply
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': '3',
                'required': 'required'
            })
        }
        labels = {
            'content': '回覆內容'
        }
