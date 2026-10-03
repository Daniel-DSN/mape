# generate affiliate links

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Affiliate
- **docId**: 921

## Overview

generate affiliate links

- **Last modified**: 2022-06-07 14:08:09
- **Views**: 41862
- **Auth type**: 0
- **Path**: `aliexpress.affiliate.link.generate`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `ship_to_country` | String | no | The two-digit country code indicates the country in which you are promoting |
| `app_signature` | String | no | API signature |
| `promotion_link_type` | Number | yes | promotion link type: 0 for normal link which has standard commission , and 2 for hot link which has hot product commission |
| `source_values` | String | yes | original link or value; max 50 link in one request |
| `tracking_id` | String | yes | your trackingId |

## Common (system) parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `app_key` | String | yes | Unique app ID issued by AE Open Platform console when you apply for an app category |
| `timestamp` | String | yes | The time stamp of the request e.g. 2022-04-28 10:46:37 (TOP Protocol) or 1651113997000 (GOP Protocol), with less than 7200s difference from UTC time |
| `access_token` | String | no | API interface call credentials |
| `sign_method` | String | yes | The HMAC hash algorithm you are using to calculate your signature |
| `sign` | String | yes | Part of the authentication process that is used for identifying and verifying who is sending a request (click [here](https://developers.aliexpress.com/doc.htm?docId=107468&docType=1) for details) |

## Response parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `resp_result` | Object | no | Respond result |
| `resp_result.resp_code` | Number | no | Respond status code |
| `resp_result.resp_msg` | String | no | Description of the respond status code |
| `resp_result.result` | Object | no | Detail of the respond |
| `resp_result.result.promotion_links` | Object[] | no | list of promotion link |
| `resp_result.result.promotion_links.message` | String | no | Possible explanation of the call result |
| `resp_result.result.promotion_links.promotion_link` | String | no | promotion link |
| `resp_result.result.promotion_links.source_value` | String | no | Original link or value |
| `resp_result.result.total_result_count` | Number | no | numbers of respond result |
| `resp_result.result.tracking_id` | String | no | Tracking Id |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.affiliate.link.generate' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051533527' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'ship_to_country=FR' \\
-d 'app_signature=asdasdas' \\
-d 'promotion_link_type=0' \\
-d 'source_values=https%3A%2F%2Fwww.aliexpress.com%2Chttps%3A%2F%2Fbest.aliexpress.com' \\
-d 'tracking_id=default' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.affiliate.link.generate')
request.add_api_param('ship_to_country', 'FR')
request.add_api_param('app_signature', 'asdasdas')
request.add_api_param('promotion_link_type', '0')
request.add_api_param('source_values', 'https://www.aliexpress.com,https://best.aliexpress.com')
request.add_api_param('tracking_id', 'default')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "resp_result": {
 "result": {
 "total_result_count": "2",
 "promotion_links": [
 {
 "promotion_link": "http://s.click.aliexpress.com/e/1sssdasdas",
 "message": "Success",
 "source_value": "http://aliexpress.com"
 }
 ],
 "tracking_id": "default"
 },
 "resp_code": "200",
 "resp_msg": "success"
 },
 "request_id": "0ba2887315178178017221014"
}
```
