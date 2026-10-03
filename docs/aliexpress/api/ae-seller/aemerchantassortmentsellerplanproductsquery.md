# 指定商机的报名状态查询

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 980

## Overview

指定商机的报名状态查询

- **Last modified**: 2022-07-21 10:34:55
- **Views**: 1652
- **Auth type**: 1
- **Path**: `ae.merchant.assortment.seller.plan.products.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `planId` | Number | no | 计划ID |
| `topCategoryId` | Number | no | 一级类目ID |
| `leafCategoryId` | Number | no | 叶子类目ID |
| `categoryPath` | String[] | no | 类目数组 |
| `countGroupEnum` | String | no | 商品分组 |
| `productStatus` | Number | no | 商品查询状态 |
| `productIds` | Number[] | no | 商品ID列表 |
| `productName` | String | no | 商品名称 |
| `productId` | String | no | 商品ID |
| `productPublishTimeStart` | Number | no | 商品发布时间 时间戳 毫秒 |
| `productPublishTimeEnd` | Number | no | 商品结束时间 时间戳 毫秒 |
| `planType` | Number | no | 机会类型 |
| `productApplyStatus` | Number | no | 商品报名状态 0-全部，1-未报名，2-已报名 |
| `pageNo` | Number | yes | 分页查询 - 开始页码 |
| `pageSize` | Number | yes | 分页查询 - 每页记录数 |
| `sort` | String | no | 排序字段，"sort": {"startTime": "asc"} |

## Common (system) parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `app_key` | String | yes | Unique app ID issued by AE Open Platform console when you apply for an app category |
| `timestamp` | String | yes | The time stamp of the request e.g. 2022-04-28 10:46:37 (TOP Protocol) or 1651113997000 (GOP Protocol), with less than 7200s difference from UTC time |
| `access_token` | String | yes | API interface call credentials |
| `sign_method` | String | yes | The HMAC hash algorithm you are using to calculate your signature |
| `sign` | String | yes | Part of the authentication process that is used for identifying and verifying who is sending a request (click [here](https://developers.aliexpress.com/doc.htm?docId=107468&docType=1) for details) |

## Response parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `success` | Boolean | yes | - |
| `error_code` | String | yes | - |
| `type` | String | yes | - |
| `error` | String | yes | - |
| `data` | Object | yes | - |
| `data.page_info` | Object | yes | - |
| `data.page_info.current` | Number | yes | - |
| `data.page_info.total` | Number | yes | - |
| `data.page_info.page_size` | Number | yes | - |
| `data.data_source` | Object[] | yes | - |
| `data.data_source.admin_member_seq` | Number | yes | - |
| `data.data_source.stock_count` | Number | yes | - |
| `data.data_source.models` | String | yes | - |
| `data.data_source.product_id` | Number | yes | - |
| `data.data_source.category_path` | String | yes | - |
| `data.data_source.product_create_time` | String | yes | - |
| `data.data_source.makes` | String | yes | - |
| `data.data_source.trims` | String | yes | - |
| `data.data_source.product_status` | Number | yes | - |
| `data.data_source.inventory` | String | yes | - |
| `data.data_source.years` | String | yes | - |
| `data.data_source.product_name` | String | yes | - |
| `data.data_source.total_product_count` | Number | yes | - |
| `data.data_source.has_inventory` | Boolean | yes | - |
| `data.data_source.product_detail_url` | String | yes | - |
| `data.data_source.selling_price` | String | yes | - |
| `data.data_source.product_status_text` | String | yes | - |
| `data.data_source.main_img_url` | String | yes | - |
| `data.data_source.has_applied` | Boolean | yes | - |
| `data.data_source.audit_comment` | String | yes | - |
| `data.data_source.attributes` | Object[] | yes | - |
| `data.data_source.attributes.values` | Object[] | yes | - |
| `data.data_source.attributes.values.id` | Number | yes | - |
| `data.data_source.attributes.values.label` | String | yes | - |
| `data.data_source.attributes.id` | Number | yes | - |
| `data.data_source.attributes.label` | String | yes | - |
| `data.data_source.currency_code` | String | yes | - |
| `data.data_source.car_info_attributes` | String | yes | - |

## Request example (cURL)

```bash
curl -X POST url + 'ae.merchant.assortment.seller.plan.products.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051594785' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'planId=-' \\
-d 'topCategoryId=-' \\
-d 'leafCategoryId=-' \\
-d 'categoryPath=-' \\
-d 'countGroupEnum=-' \\
-d 'productStatus=-' \\
-d 'productIds=-' \\
-d 'productName=-' \\
-d 'productId=-' \\
-d 'productPublishTimeStart=-' \\
-d 'productPublishTimeEnd=-' \\
-d 'planType=-' \\
-d 'productApplyStatus=-' \\
-d 'pageNo=-' \\
-d 'pageSize=-' \\
-d 'sort=-' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('ae.merchant.assortment.seller.plan.products.query')
request.add_api_param('planId', '-')
request.add_api_param('topCategoryId', '-')
request.add_api_param('leafCategoryId', '-')
request.add_api_param('categoryPath', '-')
request.add_api_param('countGroupEnum', '-')
request.add_api_param('productStatus', '-')
request.add_api_param('productIds', '-')
request.add_api_param('productName', '-')
request.add_api_param('productId', '-')
request.add_api_param('productPublishTimeStart', '-')
request.add_api_param('productPublishTimeEnd', '-')
request.add_api_param('planType', '-')
request.add_api_param('productApplyStatus', '-')
request.add_api_param('pageNo', '-')
request.add_api_param('pageSize', '-')
request.add_api_param('sort', '-')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "data": {
 "page_info": {
 "current": "1",
 "total": "3",
 "page_size": "20"
 },
 "data_source": [
 {
 "has_inventory": "true",
 "selling_price": "11.0 - 11.0",
 "models": "Marrua-Marrua,Marrua-Marrua,S10-S10,S10-S10,S10-S10",
 "product_detail_url": "https://www.aliexpress.com/item/1005004494011826.html",
 "stock_count": "1111",
 "admin_member_seq": "200042360",
 "main_img_url": "http://ae01.alicdn.com/kf/S6d6ad3acd9d047ab90b50b239c3ea068W.jpeg",
 "makes": "AGRALE,AGRALE,CHEVROLET,CHEVROLET,CHEVROLET",
 "trims": "2.8---AM50L,2.8---AM50L,2.8-TDi-TDi-7,2.8-TDi-TDi-7,2.8-TDi-TDi-7",
 "product_status": "0",
 "inventory": "null",
 "product_name": "test111",
 "years": "2010,2008,2001,2003,2010",
 "currency_code": "USD",
 "product_create_time": "2022-07-05 05:35:43",
 "total_product_count": "1111",
 "category_path": "Automobiles, Parts \& Accessories \> Car Lights \> Car Headlight Bulbs(LED)",
 "product_status_text": "Product audit reject",
 "product_id": "1005004494011826",
 "audit_comment": "[{\\"actualValues\\":\\"Product audit category : Automobiles, Parts \& Accessories \> Car Lights \> Car Headlight Bulbs(LED)\\",\\"compareName\\":\\"Category is mismatching\\",\\"requiredValues\\":\\"Product audit category : Automobiles, Parts \& Accessories \> Auto Replacement Parts \> Suspension \& Steering \> Steering Wheels \& Steering Wheel Hubs\\"}]",
 "has_applied": "true",
 "attributes": [
 {
 "values": [
 {
 "id": "203062806",
 "label": "other"
 }
 ],
 "id": "2",
 "label": "Brand Name"
 }
 ],
 "car_info_attributes": "null"
 }
 ]
 },
 "success": "true",
 "error_code": "null",
 "type": "null",
 "error": "null",
 "request_id": "0ba2887315178178017221014"
}
```
