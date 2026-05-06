"""
從SQLite到MySQL的資料匯入管理命令
"""

from django.core.management.base import BaseCommand
import sys
import os

class Command(BaseCommand):
    help = '從SQLite匯入資料到MySQL資料庫'

    def handle(self, *args, **options):
        self.stdout.write('開始執行匯入程序...')
        
        # 導入匯入腳本
        sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
        from django.W11.import_data_to_mysql import main
        
        # 執行匯入
        main()
        
        self.stdout.write(self.style.SUCCESS('匯入完成!')) 