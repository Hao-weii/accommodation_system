from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.forms import inlineformset_factory
from .models import Property, PropertyImage
from .forms import PropertyForm, PropertyImageForm
from rest_framework import viewsets, filters, pagination
from django_filters.rest_framework import DjangoFilterBackend
from .serializers import PropertySerializer
from rest_framework.permissions import IsAuthenticated


def property_list(request):
    """顯示房源列表"""
    properties = Property.objects.filter(status='AVAILABLE')
    return render(request, 'properties/property_list.html', {'properties': properties})


def property_detail(request, pk):
    """顯示房源詳情"""
    property = get_object_or_404(Property, pk=pk)
    return render(request, 'properties/property_detail.html', {'property': property})


def property_search(request):
    """搜索房源"""
    query = request.GET.get('q', '')
    properties = Property.objects.filter(
        title__icontains=query) if query else Property.objects.none()
    return render(request, 'properties/property_list.html', {'properties': properties})


def property_filter(request):
    """篩選房源"""
    city = request.GET.get('city')
    price_min = request.GET.get('price_min')
    price_max = request.GET.get('price_max')

    properties = Property.objects.all()

    if city:
        properties = properties.filter(city=city)
    if price_min:
        properties = properties.filter(price_per_day__gte=price_min)
    if price_max:
        properties = properties.filter(price_per_day__lte=price_max)

    return render(request, 'properties/property_list.html', {'properties': properties})


@login_required
def property_create(request):
    """創建房源，包含圖片上傳"""
    PropertyImageFormSet = inlineformset_factory(
        Property,
        PropertyImage,
        form=PropertyImageForm,
        extra=3,
        can_delete=False
    )

    if request.method == 'POST':
        form = PropertyForm(request.POST, request.FILES)
        formset = PropertyImageFormSet(request.POST, request.FILES)

        if form.is_valid() and formset.is_valid():
            property_instance = form.save(commit=False)
            property_instance.owner = request.user
            property_instance.save()

            formset.instance = property_instance
            formset.save()

            messages.success(request, '房源及圖片已成功創建')
            return redirect('properties:property_detail', pk=property_instance.pk)
        else:
            for field, errors in form.errors.items():
                field_label = form.fields[field].label if field in form.fields else field
                for error in errors:
                    messages.error(request, f"{field_label}: {error}")

            for form_in_formset in formset:
                for field, errors in form_in_formset.errors.items():
                    for error in errors:
                        field_label = form_in_formset.fields[field].label if field in form_in_formset.fields else field
                        img_prefix = f"圖片 {form_in_formset.prefix.split('-')[-1] if '-' in form_in_formset.prefix else ''}"
                        messages.error(
                            request, f"{img_prefix}: {field_label}: {error}")
            for error in formset.non_form_errors():
                messages.error(request, f"圖片上傳總體錯誤: {error}")

            print(f"主表單驗證失敗: {form.errors}")
            print(f"圖片 Formset 驗證失敗: {formset.errors}")
            print(f"圖片 Formset non-form 錯誤: {formset.non_form_errors()}")

    else:
        form = PropertyForm()
        formset = PropertyImageFormSet()

    return render(request, 'properties/property_form.html', {'form': form, 'formset': formset})


@login_required
def property_edit(request, pk):
    """編輯房源"""
    property = get_object_or_404(Property, pk=pk)
    if request.user != property.owner:
        messages.error(request, '您沒有權限編輯此房源')
        return redirect('properties:property_detail', pk=pk)

    if request.method == 'POST':
        form = PropertyForm(request.POST, request.FILES, instance=property)
        if form.is_valid():
            form.save()
            messages.success(request, '房源已成功更新')
            return redirect('properties:property_detail', pk=pk)
    else:
        form = PropertyForm(instance=property)

    return render(request, 'properties/property_form.html', {'form': form})


@login_required
def property_delete(request, pk):
    """刪除房源"""
    property = get_object_or_404(Property, pk=pk)
    if request.user != property.owner:
        messages.error(request, '您沒有權限刪除此房源')
        return redirect('properties:property_detail', pk=pk)

    if request.method == 'POST':
        property.delete()
        messages.success(request, '房源已成功刪除')
        return redirect('properties:property_list')

    return render(request, 'properties/property_confirm_delete.html', {'property': property})


@login_required
def property_images(request, pk):
    """管理房源圖片"""
    property = get_object_or_404(Property, pk=pk)
    if request.user != property.owner:
        messages.error(request, '您沒有權限管理此房源的圖片')
        return redirect('properties:property_detail', pk=pk)

    images = property.images.all()
    return render(request, 'properties/property_images.html', {'property': property, 'images': images})


@login_required
def upload_images(request, pk):
    """上傳房源圖片"""
    property = get_object_or_404(Property, pk=pk)
    if request.user != property.owner:
        messages.error(request, '您沒有權限上傳此房源的圖片')
        return redirect('properties:property_detail', pk=pk)

    if request.method == 'POST':
        form = PropertyImageForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.save(commit=False)
            image.property = property
            image.save()
            messages.success(request, '圖片已成功上傳')
            return redirect('properties:property_images', pk=pk)
    else:
        form = PropertyImageForm()

    return render(request, 'properties/upload_images.html', {'form': form, 'property': property})


@login_required
def delete_image(request, image_pk):
    """刪除房源圖片"""
    image = get_object_or_404(PropertyImage, pk=image_pk)
    if request.user != image.property.owner:
        messages.error(request, '您沒有權限刪除此圖片')
        return redirect('properties:property_detail', pk=image.property.pk)

    property_pk = image.property.pk
    image.delete()
    messages.success(request, '圖片已成功刪除')
    return redirect('properties:property_images', pk=property_pk)


@login_required
def host_properties(request):
    """顯示房東的所有房源"""
    properties = Property.objects.filter(owner=request.user)
    return render(request, 'properties/host_properties.html', {'properties': properties})


class PropertyViewSet(viewsets.ModelViewSet):
    queryset = Property.objects.all()
    serializer_class = PropertySerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['city', 'status', 'price_per_day']
    search_fields = ['title', 'city', 'description']
    ordering_fields = ['price_per_day', 'created_at']
    ordering = ['-created_at']
    pagination_class = pagination.PageNumberPagination
    permission_classes = [IsAuthenticated]
    """
    list:
    取得房源列表，可搜尋、排序、分頁。
    retrieve:
    取得單一房源詳情。
    create:
    新增房源（需登入）。
    update:
    更新房源（需登入）。
    delete:
    刪除房源（需登入）。
    """
