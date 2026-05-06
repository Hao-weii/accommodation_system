# 共享住宿訂房系統 RESTful API 規格草案

---

## Users 使用者

| 路徑                       | 方法   | 說明             | 權限         |
|----------------------------|--------|------------------|--------------|
| /api/users/register        | POST   | 註冊新帳號       | 公開         |
| /api/users/login           | POST   | 登入             | 公開         |
| /api/users/forgot-password | POST   | 忘記密碼         | 公開         |
| /api/users/reset-password  | POST   | 重設密碼         | 公開         |
| /api/users/me              | GET    | 取得個人資料     | 已登入       |
| /api/users/me              | PUT/PATCH | 更新個人資料  | 已登入       |
| /api/users/me/avatar       | POST   | 上傳頭像         | 已登入       |

---

## Properties 房源

| 路徑                          | 方法   | 說明               | 權限         |
|-------------------------------|--------|--------------------|--------------|
| /api/properties               | GET    | 房源列表           | 公開         |
| /api/properties/search        | GET    | 房源搜尋           | 公開         |
| /api/properties/{id}          | GET    | 房源詳情           | 公開         |
| /api/properties               | POST   | 新增房源           | 房東         |
| /api/properties/{id}          | PUT/PATCH | 編輯房源        | 房東/管理員  |
| /api/properties/{id}          | DELETE | 刪除房源           | 房東/管理員  |
| /api/properties/{id}/photos   | POST   | 上傳房源照片       | 房東         |
| /api/properties/{id}/photos/{photo_id} | DELETE | 刪除照片   | 房東         |
| /api/properties/{id}/calendar | GET    | 取得房源日曆       | 公開         |
| /api/properties/{id}/calendar/block | POST | 封鎖日期      | 房東         |
| /api/properties/{id}/calendar/block | DELETE | 解除封鎖    | 房東         |

---

## Bookings 預訂

| 路徑                          | 方法   | 說明               | 權限         |
|-------------------------------|--------|--------------------|--------------|
| /api/bookings                 | POST   | 建立預訂           | 旅客         |
| /api/bookings/my-bookings     | GET    | 我的訂單列表       | 旅客         |
| /api/bookings/{id}            | GET    | 訂單詳情           | 旅客/房東    |
| /api/bookings/{id}/cancel     | POST   | 取消預訂           | 旅客/房東    |
| /api/host/bookings            | GET    | 房東收到的訂單     | 房東         |

---

## Payments 金流

| 路徑                              | 方法   | 說明               | 權限         |
|-----------------------------------|--------|--------------------|--------------|
| /api/payments/create-intent       | POST   | 建立付款意圖       | 旅客         |
| /api/payments/webhook             | POST   | 支付平台 webhook   | 支付平台     |
| /api/payments/refunds             | POST   | 發起退款           | 管理員/系統  |

---

## Reviews 評價

| 路徑                                 | 方法   | 說明               | 權限         |
|--------------------------------------|--------|--------------------|--------------|
| /api/reviews                        | POST   | 提交評價           | 旅客         |
| /api/properties/{property_id}/reviews | GET  | 房源評價列表       | 公開         |
| /api/reviews/{review_id}/respond     | POST   | 房東回應評價       | 房東         |

---

## Favorites 收藏

| 路徑                          | 方法   | 說明               | 權限         |
|-------------------------------|--------|--------------------|--------------|
| /api/favorites                | GET    | 收藏列表           | 已登入       |
| /api/favorites                | POST   | 收藏房源           | 已登入       |
| /api/favorites/{id}           | DELETE | 取消收藏           | 已登入       |

---

## Admin 後台

| 路徑                          | 方法   | 說明               | 權限         |
|-------------------------------|--------|--------------------|--------------|
| /api/admin/users              | GET    | 使用者列表         | 管理員       |
| /api/admin/users/{id}         | GET    | 使用者詳情         | 管理員       |
| /api/admin/users/{id}         | PUT    | 更新使用者         | 管理員       |
| /api/admin/users/{id}         | DELETE | 刪除使用者         | 管理員       |
| /api/admin/properties         | GET    | 房源列表           | 管理員       |
| /api/admin/properties/{id}    | GET    | 房源詳情           | 管理員       |
| /api/admin/properties/{id}    | PUT    | 更新房源           | 管理員       |
| /api/admin/properties/{id}    | DELETE | 刪除房源           | 管理員       |
| /api/admin/bookings           | GET    | 訂單列表           | 管理員       |
| /api/admin/bookings/{id}      | GET    | 訂單詳情           | 管理員       |
| /api/admin/bookings/{id}      | PUT    | 更新訂單           | 管理員       |
| /api/admin/reviews            | GET    | 評價列表           | 管理員       |
| /api/admin/reviews/{id}       | PUT    | 更新評價           | 管理員       |
| /api/admin/reviews/{id}       | DELETE | 刪除評價           | 管理員       |
| /api/admin/transactions       | GET    | 交易列表           | 管理員       | 