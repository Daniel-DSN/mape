# AE DS Order Create and Pay API

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Dropshipper
- **docId**: 1615

## Overview

API for place order in DS business

- **Last modified**: 2024-04-29 13:36:13
- **Views**: 28922
- **Auth type**: 1
- **Path**: `aliexpress.ds.order.create`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `ds_extend_request` | Object | no | DS ExtendParam |
| `ds_extend_request.promotion` | Object | no | promotionCode |
| `ds_extend_request.promotion.promotion_channel_info` | String | no | promotionChannelInfo |
| `ds_extend_request.promotion.promotion_activity_id` | String | no | promotion id from coupon query API's field "dsCouponId" |
| `ds_extend_request.payment` | Object | no | {"payment":{"pay_currency":"xxx"}} |
| `ds_extend_request.payment.pay_currency` | String | no | USD |
| `ds_extend_request.payment.try_to_pay` | String | no | Please auth your account as DS Before set it true |
| `ds_extend_request.trade_extra_param` | Object | no | whether it is wholesale |
| `ds_extend_request.trade_extra_param.business_model` | String | no | "wholesale" for wholesale model, "retail" for retail model, default for retail model |
| `ds_extend_request.trade_extra_param.customize_sku_map` | Object | no | key is sku_id, value is customize_id |
| `ds_extend_request.trade_extra_param.nat_addr` | String | no | SA natAddr |
| `ds_extend_request.trade_extra_param.birthday` | String | no | Recipient's Birthday. This field is mandatory if the destination country is Brazil (BR). Format: ddMMyyyy (Day-Month-Year, 8 digits, no separators). Example: 01022026 represents February 1st, 2026. |
| `ds_extend_request.channel_strategy` | String | no | channel_strategy |
| `param_place_order_request4_open_api_d_t_o` | Object | yes | specific order parameters |
| `param_place_order_request4_open_api_d_t_o.out_order_id` | String | no | outer order id, used for idempotent checkout |
| `param_place_order_request4_open_api_d_t_o.logistics_address` | Object | yes | logistic address information |
| `param_place_order_request4_open_api_d_t_o.logistics_address.address` | String | yes | address information |
| `param_place_order_request4_open_api_d_t_o.logistics_address.address2` | String | no | address extension information |
| `param_place_order_request4_open_api_d_t_o.logistics_address.city` | String | yes | city |
| `param_place_order_request4_open_api_d_t_o.logistics_address.contact_person` | String | no | contact person |
| `param_place_order_request4_open_api_d_t_o.logistics_address.country` | String | yes | receiver country |
| `param_place_order_request4_open_api_d_t_o.logistics_address.cpf` | String | no | taxpayer identification number |
| `param_place_order_request4_open_api_d_t_o.logistics_address.full_name` | String | no | receiver full name |
| `param_place_order_request4_open_api_d_t_o.logistics_address.locale` | String | no | internationalization locale |
| `param_place_order_request4_open_api_d_t_o.logistics_address.mobile_no` | String | no | mobile phone number |
| `param_place_order_request4_open_api_d_t_o.logistics_address.passport_no` | String | no | passport number |
| `param_place_order_request4_open_api_d_t_o.logistics_address.passport_no_date` | String | no | passport expiry date |
| `param_place_order_request4_open_api_d_t_o.logistics_address.passport_organization` | String | no | passport issuing agency |
| `param_place_order_request4_open_api_d_t_o.logistics_address.phone_country` | String | no | country code of the phone |
| `param_place_order_request4_open_api_d_t_o.logistics_address.province` | String | yes | province |
| `param_place_order_request4_open_api_d_t_o.logistics_address.tax_number` | String | no | tax number |
| `param_place_order_request4_open_api_d_t_o.logistics_address.zip` | String | no | zip code |
| `param_place_order_request4_open_api_d_t_o.logistics_address.rut_no` | String | no | Chile tax number (not used) |
| `param_place_order_request4_open_api_d_t_o.logistics_address.foreigner_passport_no` | String | no | foreign tax number (registration card number or passport number is required for Korean foreigners) |
| `param_place_order_request4_open_api_d_t_o.logistics_address.is_foreigner` | String | no | whether it is a foreigner |
| `param_place_order_request4_open_api_d_t_o.logistics_address.vat_no` | String | no | vat tax number |
| `param_place_order_request4_open_api_d_t_o.logistics_address.tax_company` | String | no | company name |
| `param_place_order_request4_open_api_d_t_o.logistics_address.location_tree_address_id` | String | no | location tree address id |
| `param_place_order_request4_open_api_d_t_o.product_items` | Object[] | yes | product attributes |
| `param_place_order_request4_open_api_d_t_o.product_items.product_count` | Number | yes | product count |
| `param_place_order_request4_open_api_d_t_o.product_items.product_id` | Number | yes | product id |
| `param_place_order_request4_open_api_d_t_o.product_items.sku_attr` | String | no | product sku |
| `param_place_order_request4_open_api_d_t_o.product_items.logistics_service_name` | String | no | logistics service name |
| `param_place_order_request4_open_api_d_t_o.product_items.order_memo` | String | no | user Comments |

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
| `result.error_code` | String | no | errorCode |
| `result.error_msg` | String | no | errorMsg |
| `result.order_list` | Number[] | no | orderList |
| `result.is_success` | Boolean | no | success |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.ds.order.create' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051578479' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'ds_extend_request=%7B%22trade_extra_param%22%3A%7B%22birthday%22%3A%2201022026%22%2C%22customize_sku_map%22%3A%7B%22skuId%22%3A%22customize_id%22%7D%2C%22nat_addr%22%3A%22ABCD0000%22%2C%22business_model%22%3A%22%5C%22wholesale%5C%22%2C%5C%22retail%5C%22%22%7D%2C%22payment%22%3A%7B%22try_to_pay%22%3A%22false%22%2C%22pay_currency%22%3A%22USD%22%7D%2C%22channel_strategy%22%3A%22channel_strategy%22%2C%22promotion%22%3A%7B%22promotion_activity_id%22%3A%22304444%22%2C%22promotion_channel_info%22%3A%22promotionChannelInfo%22%7D%7D' \\
-d 'param_place_order_request4_open_api_d_t_o=%7B%22product_items%22%3A%5B%7B%22logistics_service_name%22%3A%22EPAM%22%2C%22sku_attr%22%3A%2214%3A70221%22%2C%22product_count%22%3A%222%22%2C%22product_id%22%3A%221223211%22%2C%22order_memo%22%3A%22Please+put+it+in+a+gift+box.%22%7D%2C%7B%22logistics_service_name%22%3A%22EPAM%22%2C%22sku_attr%22%3A%2214%3A70221%22%2C%22product_count%22%3A%222%22%2C%22product_id%22%3A%221223211%22%2C%22order_memo%22%3A%22Please+put+it+in+a+gift+box.%22%7D%5D%2C%22logistics_address%22%3A%7B%22zip%22%3A%2212222%22%2C%22rut_no%22%3A%22123-K%22%2C%22country%22%3A%22RU%22%2C%22address%22%3A%22sh+Kashirskoe+dom+142+%28QIWI%29%22%2C%22passport_no_date%22%3A%2202-23-2018%22%2C%22address2%22%3A%22sh+Kashirskoe+dom+142+%28QIWI%29%22%2C%22city%22%3A%22Mosco%22%2C%22contact_person%22%3A%22RU++TEST+TEST%22%2C%22mobile_no%22%3A%2212334445%22%2C%22passport_no%22%3A%2212345%22%2C%22locale%22%3A%22en_US%22%2C%22foreigner_passport_no%22%3A%22123456789%22%2C%22location_tree_address_id%22%3A%22903200190000000000-903200190137000000%22%2C%22full_name%22%3A%22RU++TEST+TEST%22%2C%22province%22%3A%22Mosco%22%2C%22is_foreigner%22%3A%22true%22%2C%22tax_number%22%3A%22xxx%22%2C%22tax_company%22%3A%22Soceite+General%22%2C%22cpf%22%3A%22111%22%2C%22passport_organization%22%3A%22xxxx%22%2C%22phone_country%22%3A%22%2B7%22%2C%22vat_no%22%3A%22123456778%22%7D%2C%22out_order_id%22%3A%22123456789%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.ds.order.create')
request.add_api_param('ds_extend_request', '{\\"trade_extra_param\\":{\\"birthday\\":\\"01022026\\",\\"customize_sku_map\\":{\\"skuId\\":\\"customize_id\\"},\\"nat_addr\\":\\"ABCD0000\\",\\"business_model\\":\\"\\\\\\"wholesale\\\\\\",\\\\\\"retail\\\\\\"\\"},\\"payment\\":{\\"try_to_pay\\":\\"false\\",\\"pay_currency\\":\\"USD\\"},\\"channel_strategy\\":\\"channel_strategy\\",\\"promotion\\":{\\"promotion_activity_id\\":\\"304444\\",\\"promotion_channel_info\\":\\"promotionChannelInfo\\"}}')
request.add_api_param('param_place_order_request4_open_api_d_t_o', '{\\"product_items\\":[{\\"logistics_service_name\\":\\"EPAM\\",\\"sku_attr\\":\\"14:70221\\",\\"product_count\\":\\"2\\",\\"product_id\\":\\"1223211\\",\\"order_memo\\":\\"Please put it in a gift box.\\"},{\\"logistics_service_name\\":\\"EPAM\\",\\"sku_attr\\":\\"14:70221\\",\\"product_count\\":\\"2\\",\\"product_id\\":\\"1223211\\",\\"order_memo\\":\\"Please put it in a gift box.\\"}],\\"logistics_address\\":{\\"zip\\":\\"12222\\",\\"rut_no\\":\\"123-K\\",\\"country\\":\\"RU\\",\\"address\\":\\"sh Kashirskoe dom 142 (QIWI)\\",\\"passport_no_date\\":\\"02-23-2018\\",\\"address2\\":\\"sh Kashirskoe dom 142 (QIWI)\\",\\"city\\":\\"Mosco\\",\\"contact_person\\":\\"RU TEST TEST\\",\\"mobile_no\\":\\"12334445\\",\\"passport_no\\":\\"12345\\",\\"locale\\":\\"en_US\\",\\"foreigner_passport_no\\":\\"123456789\\",\\"location_tree_address_id\\":\\"903200190000000000-903200190137000000\\",\\"full_name\\":\\"RU TEST TEST\\",\\"province\\":\\"Mosco\\",\\"is_foreigner\\":\\"true\\",\\"tax_number\\":\\"xxx\\",\\"tax_company\\":\\"Soceite General\\",\\"cpf\\":\\"111\\",\\"passport_organization\\":\\"xxxx\\",\\"phone_country\\":\\"+7\\",\\"vat_no\\":\\"123456778\\"},\\"out_order_id\\":\\"123456789\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_msg": "PARM_ILLEGL",
 "error_code": "PARM_ILLEGL",
 "is_success": "true",
 "order_list": [
 1000000000
 ]
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `B_DROPSHIPPER_DELIVERY_ADDRESS_VALIDATE_FAIL` | B_DROPSHIPPER_DELIVERY_ADDRESS_VALIDATE_FAIL | The address is wrong, please check the address |
| `B_DROPSHIPPER_DELIVERY_ADDRESS_CPF_CN_INVALID` | B_DROPSHIPPER_DELIVERY_ADDRESS_CPF_CN_INVALID | CPF error, please check CPF |
| `B_DROPSHIPPER_DELIVERY_ADDRESS_CPF_NOT_MATCH` | B_DROPSHIPPER_DELIVERY_ADDRESS_CPF_NOT_MATCH | CPF error, please check CPF |
| `BLACKLIST_BUYER_IN_LIST` | BLACKLIST_BUYER_IN_LIST | The user ID status is abnormal. Please try to change the user to place the order. |
| `USER_ACCOUNT_DISABLED` | USER_ACCOUNT_DISABLED | The user ID status is abnormal. Please try to change the user to place the order. |
| `PRICE_PAY_CURRENCY_ERROR` | PRICE_PAY_CURRENCY_ERROR | Products should declare as same currency. |
| `DELIVERY_METHOD_NOT_EXIST` | DELIVERY_METHOD_NOT_EXIST | Please fill valid delivery method (You can use se aliexpress.freight.query check it) |
| `INVENTORY_HOLD_ERROR` | INVENTORY_HOLD_ERROR | Inventory is insufficient or system error occured. |
| `REPEATED_ORDER_ERROR` | REPEATED_ORDER_ERROR | Duplicate order, please try again |
| `ERROR_WHEN_BUILD_FOR_PLACE_ORDER` | ERROR_WHEN_BUILD_FOR_PLACE_ORDER | Order cannot be placed,Need to contact technical support |
| `A001_ORDER_CANNOT_BE_PLACED` | A001_ORDER_CANNOT_BE_PLACED | Order cannot be placed,Need to contact technical support |
| `A002_INVALID_ZONE` | A002_INVALID_ZONE | Order cannot be placed,Need to contact technical support |
| `A003_SUSPICIOUS_BUYER` | A003_SUSPICIOUS_BUYER | Order cannot be placed,Need to contact technical support |
| `A004_CANNOT_USER_COUPON` | A004_CANNOT_USER_COUPON | Order cannot be placed,Need to contact technical support |
| `A005_INVALID_COUNTRIES` | A005_INVALID_COUNTRIES | Order cannot be placed,Need to contact technical support |
| `A006_INVALID_ACCOUNT_INFO` | A006_INVALID_ACCOUNT_INFO | Order cannot be placed,Need to contact technical support |
