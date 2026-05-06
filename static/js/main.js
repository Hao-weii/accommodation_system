// 等待 DOM 完全加載
document.addEventListener('DOMContentLoaded', function() {
    // 初始化所有工具提示
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // 自動關閉警告消息
    var alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // 表單驗證
    var forms = document.querySelectorAll('.needs-validation');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // 圖片預覽
    var imageInputs = document.querySelectorAll('.image-input');
    imageInputs.forEach(function(input) {
        input.addEventListener('change', function(e) {
            var preview = document.querySelector(input.dataset.preview);
            if (preview && e.target.files && e.target.files[0]) {
                var reader = new FileReader();
                reader.onload = function(e) {
                    preview.src = e.target.result;
                }
                reader.readAsDataURL(e.target.files[0]);
            }
        });
    });

    // 日期範圍選擇器
    var dateRanges = document.querySelectorAll('.date-range');
    dateRanges.forEach(function(dateRange) {
        var startDate = dateRange.querySelector('.start-date');
        var endDate = dateRange.querySelector('.end-date');
        
        if (startDate && endDate) {
            startDate.addEventListener('change', function() {
                endDate.min = this.value;
            });
            
            endDate.addEventListener('change', function() {
                startDate.max = this.value;
            });
        }
    });

    // 動態價格計算
    function updateTotalPrice() {
        var pricePerDay = document.querySelector('#price-per-day');
        var days = document.querySelector('#days');
        var totalPrice = document.querySelector('#total-price');
        
        if (pricePerDay && days && totalPrice) {
            var price = parseFloat(pricePerDay.value || 0);
            var numberOfDays = parseInt(days.value || 0);
            totalPrice.textContent = (price * numberOfDays).toFixed(2);
        }
    }

    var priceInputs = document.querySelectorAll('.price-input');
    priceInputs.forEach(function(input) {
        input.addEventListener('input', updateTotalPrice);
    });

    // 收藏功能
    var favoriteButtons = document.querySelectorAll('.favorite-button');
    favoriteButtons.forEach(function(button) {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            var propertyId = this.dataset.propertyId;
            
            fetch('/api/properties/' + propertyId + '/favorite/', {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'Content-Type': 'application/json'
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    this.classList.toggle('active');
                }
            });
        });
    });

    // 檢查當前URL是否包含API路徑
    if (window.location.href.indexOf('/api/users/profile') !== -1) {
        // 動態加載API特定的CSS文件
        const apiCssLink = document.createElement('link');
        apiCssLink.rel = 'stylesheet';
        apiCssLink.href = '/static/css/api-styles.css';
        document.head.appendChild(apiCssLink);
        
        console.log('API頁面檢測到，已加載特定樣式');
    }
    
    // 選擇所有可能的頭像圖片
    const avatarImages = document.querySelectorAll('img[src*="avatar"], img[src*="avatars"], img[alt*="頭像"], img[alt*="Avatar"], #current-avatar');
    
    // 為所有頭像圖片添加圓形樣式
    avatarImages.forEach(img => {
        img.style.borderRadius = '50%';
        img.style.objectFit = 'cover';
        if (img.id === 'current-avatar' || img.classList.contains('avatar')) {
            img.style.width = '150px';
            img.style.height = '150px';
        }
        console.log('圓形樣式已應用於圖片:', img.src);
    });
});

// 獲取 CSRF Token
function getCookie(name) {
    var cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        var cookies = document.cookie.split(';');
        for (var i = 0; i < cookies.length; i++) {
            var cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
} 