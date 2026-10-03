# Query the maximum number of sellable products per

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Aliexpress-Direct-Product
- **docId**: 10539

## Overview

Query the maximum number of sellable products per 

- **Last modified**: 2026-09-18 09:01:15
- **Views**: 602
- **Auth type**: 1
- **Path**: `aliexpress.seller.hosting.publish.limit.query.by.country`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | String | yes | channel seller id, which could be fetched by global.seller.relation.query |
| `ship_from_country` | String | yes | ship from country |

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
| `result` | Object | yes | Product limit response |
| `result.data` | Object | yes | Product limit data |
| `result.data.total_limit` | Number | no | Product limit number |
| `result.data.country_quota_list` | Object[] | no | Country(Regional) listing limit |
| `result.data.country_quota_list.quota_unit` | String | no | Country(Regional) limit unit |
| `result.data.country_quota_list.limit_num` | Number | no | Country(Regional) limit number |
| `result.data.country_quota_list.countries` | String[] | no | Regional countries mapping |
| `result.success` | Boolean | yes | Success or fail |
| `result.error_message` | String | yes | error message |
| `result.error_code` | String | yes | error code |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.seller.hosting.publish.limit.query.by.country' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051566951' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=1111' \\
-d 'ship_from_country=US' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.seller.hosting.publish.limit.query.by.country')
request.add_api_param('channel_seller_id', '1111')
request.add_api_param('ship_from_country', 'US')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "Fail to query hosting publish limit",
 "data": {
 "country_quota_list": [
 {
 "quota_unit": "EU",
 "countries": [],
 "limit_num": "100"
 }
 ],
 "total_limit": "1111"
 },
 "success": "true",
 "error_code": "SYSTEM_ERROR"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
