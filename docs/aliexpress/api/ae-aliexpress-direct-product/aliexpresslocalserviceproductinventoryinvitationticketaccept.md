# Overseas managed inventory offer accept

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Aliexpress-Direct-Product
- **docId**: 6998

## Overview

Overseas managed inventory offer accept

- **Last modified**: 2026-06-11 17:44:05
- **Views**: 1045
- **Auth type**: 1
- **Path**: `aliexpress.local.service.product.inventory.invitation.ticket.accept`
- **Method**: `post`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `language` | String | no | language |
| `arrival_plan_list` | Object[] | no | arrival plan list |
| `arrival_plan_list.arrival_time` | Number | no | arrival time |
| `arrival_plan_list.plan_inventory` | Number | no | plan arrival inventory count |
| `channel_seller_id` | Number | yes | channel seller id |
| `direct_inventory_count` | Number | no | direct add inventory count |
| `sku_id` | String | yes | sku id |
| `ticket_id` | Number | yes | ticket id |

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
| `result.data` | Boolean | yes | data |
| `result.success` | Boolean | yes | success |
| `result.error_message` | String | yes | error message |
| `result.error_code` | String | yes | error code |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.local.service.product.inventory.invitation.ticket.accept' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051562327' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'language=en_US' \\
-d 'arrival_plan_list=%5B%7B%22plan_inventory%22%3A%2212%22%2C%22arrival_time%22%3A%221781068393000%22%7D%5D' \\
-d 'channel_seller_id=2678881002' \\
-d 'direct_inventory_count=20' \\
-d 'sku_id=12000057835289065' \\
-d 'ticket_id=4038003' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.local.service.product.inventory.invitation.ticket.accept')
request.add_api_param('language', 'en_US')
request.add_api_param('arrival_plan_list', '[{\\"plan_inventory\\":\\"12\\",\\"arrival_time\\":\\"1781068393000\\"}]')
request.add_api_param('channel_seller_id', '2678881002')
request.add_api_param('direct_inventory_count', '20')
request.add_api_param('sku_id', '12000057835289065')
request.add_api_param('ticket_id', '4038003')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "可直接加库存量必须大于0",
 "data": "true",
 "success": "false",
 "error_code": "PARAMETER_ERROR"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
