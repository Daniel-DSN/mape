# query eancode info

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-EAN Code
- **docId**: 6687

## Overview

query eancode detail info

- **Last modified**: 2026-05-27 08:40:39
- **Views**: 1343
- **Auth type**: 1
- **Path**: `aliexpress.product.eancode.info.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `ean_code` | String | yes |  eancode |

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
| `result` | Object | yes | result |
| `result.white_image` | String | yes | white image |
| `result.leaf_cate_id` | Number | yes | category id |
| `result.product_properties` | Object[] | yes | product property |
| `result.product_properties.value_name` | String | yes | value name |
| `result.product_properties.property_name` | String | yes | property name |
| `result.product_properties.property_value_id` | Number | yes | property value id |
| `result.product_properties.property_id` | Number | yes | property value id |
| `result.scene_image` | String | yes | scene image |
| `result.description_list` | Object[] | yes | description list |
| `result.description_list.language` | String | yes | language |
| `result.description_list.text` | String | yes | text |
| `result.sale_properties` | Object[] | yes | sale property |
| `result.sale_properties.value_name` | String | yes | value name |
| `result.sale_properties.property_name` | String | yes | property name |
| `result.sale_properties.property_value_id` | Number | yes | property value id |
| `result.sale_properties.property_id` | Number | yes | property id |
| `result.length` | Number | yes | length |
| `result.error_message` | String | yes | error message |
| `result.weight` | Number | yes | weight |
| `result.error_code` | String | yes | error code |
| `result.af_id` | String[] | yes | afid list |
| `result.main_images` | String[] | yes | main images |
| `result.ean_code` | String | yes | eancode |
| `result.success` | Boolean | yes | result |
| `result.width` | Number | yes | width |
| `result.title_list` | Object[] | yes | title list |
| `result.title_list.language` | String | yes | language |
| `result.title_list.text` | String | yes | text |
| `result.height` | Number | yes | height |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.product.eancode.info.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051602532' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'ean_code=123123' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.product.eancode.info.query')
request.add_api_param('ean_code', '123123')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "null",
 "sale_properties": [
 {
 "value_name": "12v",
 "property_value_id": "4165777",
 "property_id": "35",
 "property_name": "voltage"
 }
 ],
 "length": "39",
 "weight": "1",
 "ean_code": "5060043801755",
 "title_list": [
 {
 "language": "de",
 "text": "PLATINUM Starterbatterie 020E"
 }
 ],
 "white_image": "https://fbprivacy-ae.aliexpress-inc.com/kf/S41472db179c34e09a6b812a15ca6ed2ce.png",
 "main_images": [],
 "af_id": [],
 "description_list": [
 {
 "language": "de",
 "text": "Starterbatterie | {\\"Hold-down\\":\\"B13\\",\\"Terminal Placement\\":\\"0\\",\\"Battery Capacity\\":\\"110Ah\\",\\"Length\\":\\"393mm\\",\\"Voltage\\":\\"12V\\",\\"Terminal Type\\":\\"T1\\",\\"Cold-test Current, EN\\":\\"900A\\",\\"Height\\":\\"190mm\\",\\"Width\\":\\"175mm\\"}"
 }
 ],
 "success": "true",
 "scene_image": "https://fbprivacy-ae.aliexpress-inc.com/kf/S5bbc0cdfaebf4ac693c524f540c19b22h.png",
 "width": "18",
 "error_code": "null",
 "product_properties": [
 {
 "value_name": "12v",
 "property_value_id": "4165777",
 "property_id": "35",
 "property_name": "voltage"
 }
 ],
 "leaf_cate_id": "200004094",
 "height": "19"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
