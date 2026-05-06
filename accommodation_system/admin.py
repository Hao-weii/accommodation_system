from reviews.models import Review
from payments.models import Payment
from bookings.models import Booking, HouseConditionRecord
from properties.models import Property, PropertyImage
from users.models import User
from django.contrib.auth.admin import UserAdmin
from django.contrib import admin
from django.contrib.admin import AdminSite
from django.utils.translation import gettext_lazy as _


class CustomAdminSite(AdminSite):
    # 一般設置
    site_title = _('共享住宿管理系統')
    site_header = _('共享住宿管理系統')
    index_title = _('系統管理')

    # 自定義管理首頁模板
    index_template = 'admin/custom_index.html'

    # 登入模板
    login_template = 'admin/custom_login.html'

    def get_app_list(self, request):
        """
        自定義應用程序列表的排序和分組
        """
        app_list = super().get_app_list(request)

        # 自定義應用順序
        app_order = {
            'properties': 1,
            'bookings': 2,
            'payments': 3,
            'reviews': 4,
            'users': 5,
        }

        app_list.sort(key=lambda x: app_order.get(x['app_label'], 10))
        return app_list


# 替換默認的管理站點
admin.site = CustomAdminSite()

# 註冊您的模型

admin.site.register(User, UserAdmin)
