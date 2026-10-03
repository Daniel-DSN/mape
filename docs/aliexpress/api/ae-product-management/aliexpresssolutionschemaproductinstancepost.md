# Upload product based on json schema instance

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 797

## Overview

Upload product based on json schema instance.QPS(Invoke per second) for this API is limited to 100 for each appkey and 50 for each seller.

- **Last modified**: 2022-04-14 16:50:44
- **Views**: 2444
- **Auth type**: 1
- **Path**: `aliexpress.solution.schema.product.instance.post`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `product_instance_request` | String | yes | Product instance data. The relative parameters description in schema json String are same as "aliexpress.solution.product.post" .Please note: the shipping_template_id should be replaced with your own shipping template id, which could be obtained through https://developers.aliexpress.com/en/doc.htm?docId=43456&docType=2 |
| `developer_features` | String | no | More information of the request. |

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
| `result` | Object | no | result of the product posting |
| `result.product_id` | Number | no | product id |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.solution.schema.product.instance.post' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051552244' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'product_instance_request=%7B+++++%22category_id%22%3A+348%2C+++++%22title_multi_language_list%22%3A+++++%5B+++++++++%7B+++++++++++++%22locale%22%3A+%22es_ES%22%2C+++++++++++++%22title%22%3A+%22atestproducttesttest001%22+++++++++%7D+++++%5D%2C+++++%22description_multi_language_list%22%3A+++++%5B+++++++++%7B+++++++++++++%22locale%22%3A+%22es_ES%22%2C+++++++++++++%22module_list%22%3A+++++++++++++%5B+++++++++++++++++%7B+++++++++++++++++++++%22type%22%3A+%22html%22%2C+++++++++++++++++++++%22html%22%3A+++++++++++++++++++++%7B+++++++++++++++++++++++++%22content%22%3A+%22unotesttestdescription002%22+++++++++++++++++++++%7D+++++++++++++++++%7D+++++++++++++%5D+++++++++%7D+++++%5D%2C+++++%22locale%22%3A+%22es_ES%22%2C+++++%22product_units_type%22%3A+%22100000015%22%2C+++++%22image_url_list%22%3A+++++%5B+++++++++%22https%3A%2F%2Fupload.wikimedia.org%2Fwikipedia%2Fcommons%2Fb%2Fba%2FE-SENS_architecture.jpg%22+++++%5D%2C+++++%22category_attributes%22%3A+++++%7B+++++++++%22Brand+Name%22%3A+++++++++%7B+++++++++++++%22value%22%3A+%22200010868%22+++++++++%7D%2C+++++++++%22ShirtsType%22%3A+++++++++%7B+++++++++++++%22value%22%3A+%22200001208%22+++++++++%7D%2C+++++++++%22Material%22%3A+++++++++%7B+++++++++++++%22value%22%3A+++++++++++++%5B+++++++++++++++++%22567%22+++++++++++++%5D+++++++++%7D%2C+++++++++%22SleeveLength%28cm%29%22%3A+++++++++%7B+++++++++++++%22value%22%3A+%22200001500%22+++++++++%7D+++++%7D%2C+++++%22sku_info_list%22%3A+++++%5B+++++++++%7B+++++++++++++%22sku_code%22%3A+%22WEO19293829123%22%2C+++++++++++++%22inventory%22%3A+3%2C+++++++++++++%22price%22%3A+9900%2C+++++++++++++%22discount_price%22%3A+9800%2C+++++++++++++%22sku_attributes%22%3A+++++++++++++%7B+++++++++++++++++%22Size%22%3A+++++++++++++++++%7B+++++++++++++++++++++%22alias%22%3A+%22Uni%22%2C+++++++++++++++++++++%22value%22%3A+%22200003528%22+++++++++++++++++%7D+++++++++++++%7D+++++++++%7D+++++%5D%2C+++++%22inventory_deduction_strategy%22%3A+%22payment_success_deduct%22%2C+++++%22package_weight%22%3A+1.5%2C+++++%22package_length%22%3A+10%2C+++++%22package_height%22%3A+20%2C+++++%22package_width%22%3A+30%2C+++++%22shipping_preparation_time%22%3A+3%2C+++++%22shipping_template_id%22%3A+%22714844311%22%2C+++++%22service_template_id%22%3A+%220%22+%7D' \\
-d 'developer_features=%7B%22source%22%3A%22Lengow%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.solution.schema.product.instance.post')
request.add_api_param('product_instance_request', '{ \\"category_id\\": 348, \\"title_multi_language_list\\": [ { \\"locale\\": \\"es_ES\\", \\"title\\": \\"atestproducttesttest001\\" } ], \\"description_multi_language_list\\": [ { \\"locale\\": \\"es_ES\\", \\"module_list\\": [ { \\"type\\": \\"html\\", \\"html\\": { \\"content\\": \\"unotesttestdescription002\\" } } ] } ], \\"locale\\": \\"es_ES\\", \\"product_units_type\\": \\"100000015\\", \\"image_url_list\\": [ \\"https://upload.wikimedia.org/wikipedia/commons/b/ba/E-SENS_architecture.jpg\\" ], \\"category_attributes\\": { \\"Brand Name\\": { \\"value\\": \\"200010868\\" }, \\"ShirtsType\\": { \\"value\\": \\"200001208\\" }, \\"Material\\": { \\"value\\": [ \\"567\\" ] }, \\"SleeveLength(cm)\\": { \\"value\\": \\"200001500\\" } }, \\"sku_info_list\\": [ { \\"sku_code\\": \\"WEO19293829123\\", \\"inventory\\": 3, \\"price\\": 9900, \\"discount_price\\": 9800, \\"sku_attributes\\": { \\"Size\\": { \\"alias\\": \\"Uni\\", \\"value\\": \\"200003528\\" } } } ], \\"inventory_deduction_strategy\\": \\"payment_success_deduct\\", \\"package_weight\\": 1.5, \\"package_length\\": 10, \\"package_height\\": 20, \\"package_width\\": 30, \\"shipping_preparation_time\\": 3, \\"shipping_template_id\\": \\"714844311\\", \\"service_template_id\\": \\"0\\" }')
request.add_api_param('developer_features', '{\\"source\\":\\"Lengow\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "product_id": "32985684727"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
