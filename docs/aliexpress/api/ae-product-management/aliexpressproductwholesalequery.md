# query wholesale products

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1642

## Overview

query wholesale products

- **Last modified**: 2024-07-01 19:43:51
- **Views**: 1934
- **Auth type**: 1
- **Path**: `aliexpress.product.wholesale.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param0` | Object | yes | param |
| `param0.page_size` | Number | yes | page size |
| `param0.page_index` | Number | yes | page index |
| `param0.lang` | String | yes | lang |
| `param0.product_id` | String | no | product_id |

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
| `result.ret` | Boolean | yes | success |
| `result.error_code` | String | yes | error code |
| `result.data` | Object[] | yes | itemList |
| `result.page_no` | Number | yes | page no |
| `result.page_size` | Number | yes | page size |
| `result.total_count` | Number | yes | total count |
| `result.error_message` | String | yes | error msg |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.product.wholesale.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051556630' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param0=%7B%22page_index%22%3A%221%22%2C%22product_id%22%3A%221005007245224871%22%2C%22lang%22%3A%22en_US%22%2C%22page_size%22%3A%2210%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.product.wholesale.query')
request.add_api_param('param0', '{\\"page_index\\":\\"1\\",\\"product_id\\":\\"1005007245224871\\",\\"lang\\":\\"en_US\\",\\"page_size\\":\\"10\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "ret": "true",
 "error_message": "\\"system error\\"",
 "data": [
 {
 "freightTemplateId": 200226398,
 "itemTitle": "qiaojie_api_test",
 "itemCreateTime": 1716202423847,
 "bulkDiscount": "[{\\"num\\":1,\\"off\\":2},{\\"num\\":3,\\"off\\":5},{\\"num\\":10,\\"off\\":10},{\\"num\\":100,\\"off\\":15}]",
 "itemImage": "http://ae01.alicdn.com/kf/Sd20ce0e7d1764d6eae56eece951a0d59t.jpeg",
 "itemId": 1005007032982002,
 "originalLocale": "en_US",
 "freightTemplate": "DE all free test",
 "hasRegionalPricing": true,
 "itemStatus": -2,
 "currency": "USD",
 "class": "com.aidc.supersupplier.bulk.openapi.domain.OpenAPIBProductVO",
 "priceRange": "$6.66 - $7"
 },
 {
 "freightTemplateId": 1000,
 "itemTitle": "jiaqi_test_stp_04",
 "itemCreateTime": 1712458322000,
 "bulkDiscount": "[{\\"num\\":1,\\"off\\":2},{\\"num\\":3,\\"off\\":5},{\\"num\\":999,\\"off\\":10},{\\"num\\":9999,\\"off\\":20}]",
 "itemImage": "http://ae01.alicdn.com/kf/Sd20ce0e7d1764d6eae56eece951a0d59t.jpeg",
 "itemId": 1005006784436495,
 "originalLocale": "en_US",
 "freightTemplate": "Shipping Cost Template for New Sellers",
 "hasRegionalPricing": true,
 "itemStatus": -2,
 "currency": "USD",
 "class": "com.aidc.supersupplier.bulk.openapi.domain.OpenAPIBProductVO",
 "priceRange": "$10 - $12"
 }
 ],
 "total_count": "120",
 "error_code": "\\"-1\\"",
 "page_no": "1",
 "page_size": "10"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `-1` | system error | 系统错误请稍后重试 |
