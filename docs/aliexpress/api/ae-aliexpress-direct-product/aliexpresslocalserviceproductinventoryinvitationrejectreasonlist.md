# List of reasons for rejecting overseas managed in

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Aliexpress-Direct-Product
- **docId**: 6996

## Overview


List of reasons for rejecting overseas managed inventory offers

- **Last modified**: 2026-06-11 17:41:29
- **Views**: 1426
- **Auth type**: 1
- **Path**: `aliexpress.local.service.product.inventory.invitation.reject.reason.list`
- **Method**: `post`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | yes | channel seller id |
| `language` | String | yes | language |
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
| `result.data` | Object[] | yes | data |
| `result.data.reason_name` | String | yes | reason name |
| `result.data.reason_code` | String | yes | reason code |
| `result.success` | Boolean | yes | success |
| `result.error_message` | String | yes | error message |
| `result.error_code` | String | yes | error code |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.local.service.product.inventory.invitation.reject.reason.list' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051561390' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=2678881002' \\
-d 'language=en_US' \\
-d 'sku_id=12000057835289065' \\
-d 'ticket_id=4038003' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.local.service.product.inventory.invitation.reject.reason.list')
request.add_api_param('channel_seller_id', '2678881002')
request.add_api_param('language', 'en_US')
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
 "error_message": "null",
 "data": [
 {
 "reason_code": "INVENTORY_INVITATION_REJECT_REASON_7",
 "reason_name": "The goods in transit cannot be delivered as required by the platform."
 }
 ],
 "success": "true",
 "error_code": "SUCCESS"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
