# Get product list

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 773

## Overview

Get product list

- **Last modified**: 2022-04-12 10:40:24
- **Views**: 12082
- **Auth type**: 1
- **Path**: `aliexpress.solution.product.list.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `ean_code` | String | no | query product by ean code, which is only supported for Polish seller |
| `aeop_a_e_product_list_query` | Object | no | request parameters to query |
| `aeop_a_e_product_list_query.msr_eu_id` | Number | no | Search for EU responsible person, -2 is not bind |
| `aeop_a_e_product_list_query.manufacturer_id` | Number | no | Search for Manufacturer, -2 is not bind |
| `aeop_a_e_product_list_query.store_delivery_type` | String | no | "storePickup" indicates in-store pickup and is a required field. It can support multiple values, separated by commas. "homeDelivery" indicates home delivery. Only for Saudi Arabia seller |
| `aeop_a_e_product_list_query.current_page` | Number | no | Current page of products to be needed. The default page is page 1. |
| `aeop_a_e_product_list_query.excepted_product_ids` | Number[] | no | Product Ids which needs to be excluded |
| `aeop_a_e_product_list_query.off_line_time` | Number | no | Search field by expiration date. For example, if the value for expiration date is 3, it means to query products to be offline within 3 days. |
| `aeop_a_e_product_list_query.owner_member_id` | String | no | Login ID of product owner |
| `aeop_a_e_product_list_query.page_size` | Number | no | Number of products to be queried at each page. The input value must be less than 100, the default value of which is 20. |
| `aeop_a_e_product_list_query.product_id` | Number | no | product id |
| `aeop_a_e_product_list_query.product_status_type` | String | yes | onSelling	Product operation status. Currently, it is divided into 4 types with the following input parameters respectively: onSelling; offline; auditing; and editingRequired. |
| `aeop_a_e_product_list_query.subject` | String | no | Fuzzy search field by product subject. It only supports half-width numbers in English with a length not more than 128. |
| `aeop_a_e_product_list_query.ws_display` | String | no | Reasons for product offline: expire_offline; user_offline; violate_offline; punish_offline; and degrade_offline. |
| `aeop_a_e_product_list_query.have_national_quote` | String | no | Whether having national quotation. "y" for yes, "n" for no. |
| `aeop_a_e_product_list_query.group_id` | Number | no | Search field by product groups. Enter product group id (groupId). |
| `aeop_a_e_product_list_query.gmt_create_start` | String | no | Search for products created after a specific time, format: yyyy-MM-dd hh:mm:ss |
| `aeop_a_e_product_list_query.gmt_create_end` | String | no | Search for products created before a specific time，yyyy-MM-dd hh:mm:ss |
| `aeop_a_e_product_list_query.gmt_modified_start` | String | no | Search for product modified after a specific time，yyyy-MM-dd hh:mm:ss |
| `aeop_a_e_product_list_query.gmt_modified_end` | String | no | Search for products modified before a specific time，yyyy-MM-dd hh:mm:ss |
| `aeop_a_e_product_list_query.sku_code` | String | no | merchant sku code |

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
| `result` | Object | no | result |
| `result.error_message` | String | no | error message |
| `result.error_code` | Number | no | error code |
| `result.total_page` | Number | no | total page |
| `result.success` | Boolean | no | success or not |
| `result.product_count` | Number | no | products total count |
| `result.error_msg` | String | no | error msg |
| `result.current_page` | Number | no | current page |
| `result.aeop_a_e_product_display_d_t_o_list` | Object[] | no | product list |
| `result.aeop_a_e_product_display_d_t_o_list.freight_template_id_long` | String | no | seller member seq long |
| `result.aeop_a_e_product_display_d_t_o_list.owner_member_seq_long` | String | no | freight template id long |
| `result.aeop_a_e_product_display_d_t_o_list.store_delivery_type` | String | no | "storePickup" indicates in-store pickup and is a required field. It can support multiple values, separated by commas. "homeDelivery" indicates home delivery. |
| `result.aeop_a_e_product_display_d_t_o_list.ws_offline_date` | String | no | product offline time |
| `result.aeop_a_e_product_display_d_t_o_list.ws_display` | String | no | product offline reason |
| `result.aeop_a_e_product_display_d_t_o_list.subject` | String | no | product tite |
| `result.aeop_a_e_product_display_d_t_o_list.src` | String | no | product src |
| `result.aeop_a_e_product_display_d_t_o_list.product_min_price` | String | no | min price among all skus of the product |
| `result.aeop_a_e_product_display_d_t_o_list.product_max_price` | String | no | max price among all skus of the product |
| `result.aeop_a_e_product_display_d_t_o_list.product_id` | Number | no | product id |
| `result.aeop_a_e_product_display_d_t_o_list.owner_member_seq` | Number | no | seller member seq |
| `result.aeop_a_e_product_display_d_t_o_list.owner_member_id` | String | no | seller login id |
| `result.aeop_a_e_product_display_d_t_o_list.image_u_r_ls` | String | no | product image urls |
| `result.aeop_a_e_product_display_d_t_o_list.group_id` | Number | no | group id |
| `result.aeop_a_e_product_display_d_t_o_list.gmt_modified` | String | no | time that product was modifed |
| `result.aeop_a_e_product_display_d_t_o_list.gmt_create` | String | no | time that product was created |
| `result.aeop_a_e_product_display_d_t_o_list.freight_template_id` | Number | no | freight template id |
| `result.aeop_a_e_product_display_d_t_o_list.currency_code` | String | no | currency code |
| `result.aeop_a_e_product_display_d_t_o_list.coupon_start_date` | String | no | Coupon start date, GMT+8 |
| `result.aeop_a_e_product_display_d_t_o_list.coupon_end_date` | String | no | Coupon end date, GMT+8 |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.product.list.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051547813' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'ean_code=1111111111111' \\
-d 'aeop_a_e_product_list_query=%7B%22gmt_modified_start%22%3A%222012-01-01+12%3A13%3A14%22%2C%22gmt_modified_end%22%3A%222012-01-01+12%3A13%3A14%22%2C%22manufacturer_id%22%3A%2220%22%2C%22off_line_time%22%3A%227%22%2C%22gmt_create_start%22%3A%222012-01-01+12%3A13%3A14%22%2C%22msr_eu_id%22%3A%2220%22%2C%22subject%22%3A%22knew+odd%22%2C%22have_national_quote%22%3A%22n%22%2C%22ws_display%22%3A%22expire_offline%22%2C%22product_status_type%22%3A%22onSelling%22%2C%22owner_member_id%22%3A%22aliqatest01%22%2C%22gmt_create_end%22%3A%222012-01-01+12%3A13%3A14%22%2C%22store_delivery_type%22%3A%22homeDelivery%2CstorePickup%22%2C%22group_id%22%3A%221234%22%2C%22product_id%22%3A%22123%22%2C%22excepted_product_ids%22%3A%5B%22%5B32962333569%2C32813963253%5D%22%2C%22%5B32962333569%2C32813963253%5D%22%5D%2C%22sku_code%22%3A%22123ABC%22%2C%22current_page%22%3A%222%22%2C%22page_size%22%3A%2230%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.product.list.get')
request.add_api_param('ean_code', '1111111111111')
request.add_api_param('aeop_a_e_product_list_query', '{\\"gmt_modified_start\\":\\"2012-01-01 12:13:14\\",\\"gmt_modified_end\\":\\"2012-01-01 12:13:14\\",\\"manufacturer_id\\":\\"20\\",\\"off_line_time\\":\\"7\\",\\"gmt_create_start\\":\\"2012-01-01 12:13:14\\",\\"msr_eu_id\\":\\"20\\",\\"subject\\":\\"knew odd\\",\\"have_national_quote\\":\\"n\\",\\"ws_display\\":\\"expire_offline\\",\\"product_status_type\\":\\"onSelling\\",\\"owner_member_id\\":\\"aliqatest01\\",\\"gmt_create_end\\":\\"2012-01-01 12:13:14\\",\\"store_delivery_type\\":\\"homeDelivery,storePickup\\",\\"group_id\\":\\"1234\\",\\"product_id\\":\\"123\\",\\"excepted_product_ids\\":[\\"[32962333569,32813963253]\\",\\"[32962333569,32813963253]\\"],\\"sku_code\\":\\"123ABC\\",\\"current_page\\":\\"2\\",\\"page_size\\":\\"30\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "系统异常！",
 "error_msg": "0",
 "success": "true",
 "product_count": "1201",
 "total_page": "100",
 "error_code": "16009999",
 "aeop_a_e_product_display_d_t_o_list": [
 {
 "gmt_create": "0",
 "product_max_price": "0",
 "src": "0",
 "coupon_end_date": "0",
 "subject": "knew odd",
 "product_min_price": "0",
 "ws_display": "0",
 "owner_member_seq": "0",
 "owner_member_id": "0",
 "gmt_modified": "0",
 "currency_code": "USD;RUB",
 "coupon_start_date": "0",
 "owner_member_seq_long": "0",
 "store_delivery_type": "homeDelivery",
 "image_u_r_ls": "0",
 "group_id": "123",
 "product_id": "0",
 "freight_template_id": "0",
 "freight_template_id_long": "0",
 "ws_offline_date": "0"
 }
 ],
 "current_page": "10"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
