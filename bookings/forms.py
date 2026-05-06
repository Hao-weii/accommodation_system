from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Booking


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['check_in_date', 'check_out_date', 'guest_count']
        widgets = {
            'check_in_date': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control',
                       'min': timezone.now().strftime('%Y-%m-%d')}
            ),
            'check_out_date': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control',
                       'min': timezone.now().strftime('%Y-%m-%d')}
            ),
            'guest_count': forms.NumberInput(
                attrs={'class': 'form-control', 'min': 1}
            ),
        }
        labels = {
            'check_in_date': '入住日期',
            'check_out_date': '退房日期',
            'guest_count': '入住人數',
        }

    def __init__(self, *args, **kwargs):
        # 可以接收 property 參數來進行更複雜的驗證 (例如最大人數限制)
        self.property = kwargs.pop('property', None)
        super().__init__(*args, **kwargs)

    def clean_check_in_date(self):
        check_in_date = self.cleaned_data.get('check_in_date')
        if check_in_date and check_in_date < timezone.now().date():
            raise ValidationError("入住日期不能早於今天。")
        return check_in_date

    def clean_check_out_date(self):
        check_out_date = self.cleaned_data.get('check_out_date')
        check_in_date = self.cleaned_data.get('check_in_date')

        if check_out_date and check_in_date and check_out_date <= check_in_date:
            raise ValidationError("退房日期必須晚於入住日期。")

        # 可以在這裡添加檢查日期是否已被預訂的邏輯 (需要 property)
        # if self.property and check_in_date and check_out_date:
        #     overlapping_bookings = Booking.objects.filter(
        #         property=self.property,
        #         check_in_date__lt=check_out_date,
        #         check_out_date__gt=check_in_date,
        #         status__in=['CONFIRMED', 'PENDING'] # 只檢查有效預訂
        #     ).exists()
        #     if overlapping_bookings:
        #         raise ValidationError("所選日期範圍內已有預訂。")

        return check_out_date

    def clean_guest_count(self):
        guests = self.cleaned_data.get('guest_count')
        if guests and guests <= 0:
            raise ValidationError("入住人數必須大於 0。")
        if self.property and guests and guests > self.property.max_guests:
            raise ValidationError(
                f"入住人數不能超過房源的最大容量 ({self.property.max_guests}人)。")
        return guests
