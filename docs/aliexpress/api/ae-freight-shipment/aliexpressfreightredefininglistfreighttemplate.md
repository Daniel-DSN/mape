# List all freight templates(Shipping Template)

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Freight (Shipment)
- **docId**: 686

## Overview

List all freight templates(Shipping Template)

- **Last modified**: 2022-04-07 16:13:01
- **Views**: 9727
- **Auth type**: 1
- **Path**: `aliexpress.freight.redefining.listfreighttemplate`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channelSellerId` | String | no | channelSellerId |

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
| `result_error_desc` | String | no | Error message |
| `result_success` | Boolean | no | Result of the API call |
| `aeop_freight_template_d_t_o_list` | Object[] | no | Freight template list |
| `aeop_freight_template_d_t_o_list.template_name` | String | no | Template name |
| `aeop_freight_template_d_t_o_list.is_default` | Boolean | no | Whether it is the default freight template |
| `aeop_freight_template_d_t_o_list.template_id` | Number | no | Template ID |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.freight.redefining.listfreighttemplate' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051600000' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channelSellerId=123' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.freight.redefining.listfreighttemplate')
request.add_api_param('channelSellerId', '123')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "result_error_desc": "1",
 "result_success": "true",
 "aeop_freight_template_d_t_o_list": [
 {
 "template_name": "templateName",
 "template_id": "-1",
 "is_default": "false"
 }
 ],
 "request_id": "0ba2887315178178017221014"
}
```
