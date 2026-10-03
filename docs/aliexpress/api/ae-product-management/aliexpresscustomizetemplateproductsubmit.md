# Submit new product customization information

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1967

## Overview

New interface for submitting customized product information, supporting associated customization templates

- **Last modified**: 2025-09-10 15:43:44
- **Views**: 1138
- **Auth type**: 1
- **Path**: `aliexpress.customize.template.product.submit`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param1` | Object | yes | custom info param |
| `param1.customize_dto` | Object | yes | custom info |
| `param1.customize_dto.period` | Number | yes | custom cycle |
| `param1.customize_dto.product_id` | Number | yes | product id |
| `param1.customize_dto.sku_list` | Object[] | yes | sku list |
| `param1.customize_dto.sku_list.sku_id` | Number | yes | sku id |
| `param1.customize_dto.sku_list.main_template_id` | Number | no | custom template main id |
| `param1.customize_dto.sku_list.sub_template_id` | Number | no | custom template sub id |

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
| `result.success` | Boolean | no | is success |
| `result.model` | Number | no | product id |
| `result.msg_info` | String | no | error info |
| `result.msg_code` | String | no | error code |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.customize.template.product.submit' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051554451' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param1=%7B%22customize_dto%22%3A%7B%22period%22%3A%221%22%2C%22sku_list%22%3A%5B%7B%22main_template_id%22%3A%22100000031001360%22%2C%22sku_id%22%3A%2212000050153149613%22%2C%22sub_template_id%22%3A%2210000071001360%22%7D%2C%7B%22main_template_id%22%3A%22100000031001360%22%2C%22sku_id%22%3A%2212000050153149613%22%2C%22sub_template_id%22%3A%2210000071001360%22%7D%5D%2C%22product_id%22%3A%221005007245224871%22%7D%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.customize.template.product.submit')
request.add_api_param('param1', '{\\"customize_dto\\":{\\"period\\":\\"1\\",\\"sku_list\\":[{\\"main_template_id\\":\\"100000031001360\\",\\"sku_id\\":\\"12000050153149613\\",\\"sub_template_id\\":\\"10000071001360\\"},{\\"main_template_id\\":\\"100000031001360\\",\\"sku_id\\":\\"12000050153149613\\",\\"sub_template_id\\":\\"10000071001360\\"}],\\"product_id\\":\\"1005007245224871\\"}}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "msg_code": "msg_code",
 "success": "true",
 "msg_info": "msg_info",
 "model": "1005007245224871"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
