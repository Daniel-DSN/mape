# Overseas managed product list query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Aliexpress-Direct-Product
- **docId**: 1630

## Overview

Overseas managed product list query

- **Last modified**: 2024-06-25 13:52:14
- **Views**: 13894
- **Auth type**: 1
- **Path**: `aliexpress.local.service.products.list`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | yes | seller id. refer to global.seller.relation.query#channel_seller_id find record(s) whose business_type = LOCAL_SERVICE |
| `channel` | String | yes | refer to global.seller.relation.query |
| `page_size` | Number | yes | page size |
| `search_condition_do` | Object | yes | query condition object |
| `search_condition_do.audit_failure_reason` | String | no | audit_sub_status_basic(basic info rejected),audit_sub_status_supply_price(supply price rejected),audit_sub_status_cro(cro rejected),up_shelf_product(up shelf rejected),down_shelf_product(off shelf rejected) |
| `search_condition_do.update_before` | String | no | update before case：2022-07-14 16:41:00 |
| `search_condition_do.create_before` | String | no | create before case：2022-07-14 16:41:00 |
| `search_condition_do.product_id` | Number | no | product id case：2022-07-14 16:41:00 |
| `search_condition_do.create_after` | String | no | create after case：2022-07-14 16:41:00 |
| `search_condition_do.update_after` | String | no | update after case：2022-07-14 16:41:00 |
| `search_condition_do.product_status` | String | yes | product status. enums: ONLINE /PENDING_LAUNCH /PENDING_APPROVAL/VIOLATION_QC_FAILED / OFFLINE |
| `search_condition_do.leaf_category_id` | Number | no | leaf category id |
| `search_condition_do.msr_eu_id` | Number | no | msr_eu responsible person id |
| `search_condition_do.manufacturer_id` | Number | no | manufacture id |
| `current_page` | Number | yes | current page No. |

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
| `result` | Object | yes | response |
| `result.total_page` | Number | yes | total page count of results |
| `result.success` | Boolean | yes | Request result: success, failure |
| `result.page_size` | Number | yes | page size |
| `result.total_count` | Number | yes | total result count |
| `result.current_page` | Number | yes | current page No. |
| `result.product_list` | Object[] | yes | product model list |
| `result.product_list.audit_failure_type` | String | yes | audit failure type, indicates which step is rejected. enums:1.PRODUCT_AUDIT_SUB_STATUS_BASIC 2.PRODUCT_AUDIT_SUB_STATUS_SUPPLY_PRICE 3.PRODUCT_AUDIT_SUB_STATUS_CRO 4.PRODUCT_AUDIT_SUB_STATUS_QF 5.PRODUCT_AUDIT_SUB_STATUS_SALE_PRICE 6.UP_SHELF_PRODUCT 7.DOWN_SHELF_PRODUCT 8.DELETE_PRODUCT |
| `result.product_list.currency_code` | String | yes | currency of this product |
| `result.product_list.leaf_category_id` | Number | yes | leaf category id |
| `result.product_list.shipping_template` | Number | no | shipping fee template id |
| `result.product_list.audit_failure_reason` | String | no | 审核不通过原因明细 |
| `result.product_list.modified_time` | String | yes | modified time |
| `result.product_list.product_id` | Number | yes | product_id	Number	C2	1005005099159662	商品id	Product ID gmt_create	String	C2	2023-01-02 23:47:08	创建时间	Create time |
| `result.product_list.product_min_price` | String | yes | min sku price of this product |
| `result.product_list.total_stocks` | Number | yes | total stocks of all skus |
| `result.product_list.product_max_price` | String | yes | max sku price of this product |
| `result.product_list.title` | String | yes | product title |
| `result.product_list.product_audit_status` | Number | yes | product audit status. 1 for audit passed, others for rejected |
| `result.product_list.image_urls` | String | yes | main image of this product |
| `result.product_list.created_time` | String | yes | created time |
| `result.product_list.search_sku_info_list` | Object[] | yes | sku info list of this product |
| `result.product_list.search_sku_info_list.supply_price` | String | yes | sku supply price |
| `result.product_list.search_sku_info_list.sku_audit_status` | String | yes | audit status for skus. 1 for audit passed, others for rejected. only existed when supply_price audit rejected, to reveal which sku(s) to blame. also see suggest_price & suggest_note |
| `result.product_list.search_sku_info_list.sku_stock` | Number | yes | total stocks of this sku |
| `result.product_list.search_sku_info_list.sku_warehouse_stock_list` | Object[] | yes | sku warehouse stock info |
| `result.product_list.search_sku_info_list.sku_warehouse_stock_list.warehouse_type` | String | yes | warehouse type. can only edit stock info whose type = "jit_warehouse" |
| `result.product_list.search_sku_info_list.sku_warehouse_stock_list.warehouse_name` | String | yes | warehouse name |
| `result.product_list.search_sku_info_list.sku_warehouse_stock_list.warehouse_code` | String | yes | warehouse code |
| `result.product_list.search_sku_info_list.sku_warehouse_stock_list.sellable_quantity` | Number | yes | sellable quantity |
| `result.product_list.search_sku_info_list.seller_sku` | String | yes | seller-defined sku code |
| `result.product_list.search_sku_info_list.sku_id` | Number | yes | sku id. used when edit stock info, indicate which sku's stock info to be modified |
| `result.product_list.search_sku_info_list.variation` | String | yes | variation properties |
| `result.product_list.search_sku_info_list.suggest_price` | String | yes | if this sku is audit-rejected, suggest_price indicates the price suggestion. |
| `result.product_list.search_sku_info_list.suggest_note` | String | yes | if this sku is audit-rejected, suggest_price indicates the suggestion |
| `result.product_list.search_sku_info_list.status` | String | no | whether this sku is selling or not.'active' for selling, 'inactive' for the contrary |
| `result.product_list.search_sku_info_list.effective_supply_price` | String | no | effective supply price |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.local.service.products.list' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051563425' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=2678881002' \\
-d 'channel=AE_GLOBAL' \\
-d 'page_size=20' \\
-d 'search_condition_do=%7B%22update_before%22%3A%222024-02-13+16%3A41%3A00%22%2C%22manufacturer_id%22%3A%2220%22%2C%22msr_eu_id%22%3A%2220%22%2C%22leaf_category_id%22%3A%22null%22%2C%22product_id%22%3A%22123423%22%2C%22update_after%22%3A%222024-08-13+16%3A41%3A00%22%2C%22product_status%22%3A%22ONLINE%22%2C%22create_before%22%3A%222024-08-13+16%3A41%3A00%22%2C%22create_after%22%3A%222024-02-13+16%3A41%3A00%22%2C%22audit_failure_reason%22%3A%22audit_sub_status_basic%22%7D' \\
-d 'current_page=1' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.local.service.products.list')
request.add_api_param('channel_seller_id', '2678881002')
request.add_api_param('channel', 'AE_GLOBAL')
request.add_api_param('page_size', '20')
request.add_api_param('search_condition_do', '{\\"update_before\\":\\"2024-02-13 16:41:00\\",\\"manufacturer_id\\":\\"20\\",\\"msr_eu_id\\":\\"20\\",\\"leaf_category_id\\":\\"null\\",\\"product_id\\":\\"123423\\",\\"update_after\\":\\"2024-08-13 16:41:00\\",\\"product_status\\":\\"ONLINE\\",\\"create_before\\":\\"2024-08-13 16:41:00\\",\\"create_after\\":\\"2024-02-13 16:41:00\\",\\"audit_failure_reason\\":\\"audit_sub_status_basic\\"}')
request.add_api_param('current_page', '1')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "success": "true",
 "total_count": "648",
 "total_page": "33",
 "product_list": [
 {
 "product_max_price": "234.00",
 "created_time": "2023-01-03 20:32:37",
 "product_min_price": "123.00",
 "image_urls": "http://ae01.alicdn.com/kf/Sf2c7d4ef79f641369d84fbf26892ef58T.jpg",
 "title": "gaocai 111 test 1226-0",
 "audit_failure_reason": "tbd",
 "currency_code": "CNY",
 "product_audit_status": "-1",
 "search_sku_info_list": [
 {
 "suggest_note": "null",
 "sku_warehouse_stock_list": [
 {
 "warehouse_type": "jit_warehouse",
 "warehouse_name": "官方仓-测试JIT",
 "warehouse_code": "CSC207-JIT",
 "sellable_quantity": "0"
 }
 ],
 "effective_supply_price": "232.00",
 "seller_sku": "ssss",
 "sku_stock": "0",
 "sku_id": "12000031592337460",
 "supply_price": "234.00",
 "suggest_price": "null",
 "sku_audit_status": "1",
 "variation": "Color:Yellow",
 "status": "active"
 }
 ],
 "shipping_template": "12456",
 "modified_time": "2023-01-03 20:32:37",
 "leaf_category_id": "623",
 "product_id": "1005005099869859",
 "total_stocks": "0",
 "audit_failure_type": "audit_sub_status_supply_price"
 }
 ],
 "current_page": "1",
 "page_size": "20"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
