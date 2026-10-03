# text search for ds

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Dropshipper
- **docId**: 1695

## Overview

text search for ds

- **Last modified**: 2024-08-29 16:54:29
- **Views**: 11924
- **Auth type**: 0
- **Path**: `aliexpress.ds.text.search`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `keyWord` | String | no | query word |
| `local` | String | yes | lang: en_US |
| `countryCode` | String | yes | ship to country |
| `categoryId` | Number | no | categoryId |
| `sortBy` | String | no | accept value: min_price,asc min_price,desc orders,asc orders,desc comments,asc comments,desc |
| `pageSize` | Number | no | page size |
| `pageIndex` | Number | no | page index |
| `currency` | String | yes | currency |
| `searchExtend` | Object[] | no | search extend |
| `searchExtend.searchKey` | String | no | search key |
| `searchExtend.searchValue` | String | no | search value |
| `searchExtend.max` | String | no | max |
| `searchExtend.min` | String | no | min |
| `selectionName` | String | no | text search within specific selection |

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
| `code` | String | no | code |
| `msg` | String | no | message |
| `data` | Object | no | data |
| `data.totalCount` | Number | no | total |
| `data.pageIndex` | Number | no | page index |
| `data.pageSize` | Number | no | page size |
| `data.products` | Object[] | no | products |
| `data.products.salePriceFormat` | String | no | sale price |
| `data.products.itemUrl` | String | no | item url |
| `data.products.orders` | String | no | orders |
| `data.products.score` | String | no | score |
| `data.products.title` | String | no | title |
| `data.products.itemMainPic` | String | no | item main picture url |
| `data.products.cateId` | String | no | cateId |
| `data.products.originalPriceFormat` | String | no | original price formated |
| `data.products.originMinPrice` | String | no | originMinPrice |
| `data.products.itemId` | String | no | itemId |
| `data.products.originalPrice` | String | no | originalPrice |
| `data.products.originalPriceCurrency` | String | no | originalPriceCurrency |
| `data.products.salePrice` | String | no | salePrice |
| `data.products.salePriceCurrency` | String | no | salePriceCurrency |
| `data.products.targetOriginalPrice` | String | no | targetOriginalPrice |
| `data.products.targetOriginalPriceCurrency` | String | no | targetOriginalPriceCurrency |
| `data.products.targetSalePrice` | String | no | targetSalePrice |
| `data.products.discount` | String | no | discount |
| `data.products.productVideoUrl` | String | no | product video url |
| `data.products.evaluateRate` | String | no | evaluateRate |
| `data.products.type` | String | no | "search" for search result, "recommend" for smart recommend engine result |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.ds.text.search' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051581337' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'keyWord=%E8%A3%99%E5%AD%90' \\
-d 'local=zh_CN' \\
-d 'countryCode=US' \\
-d 'categoryId=349' \\
-d 'sortBy=min_price%2Casc' \\
-d 'pageSize=20' \\
-d 'pageIndex=1' \\
-d 'currency=USD' \\
-d 'searchExtend=%5B%7B%22min%22%3A%22min%22%2C%22max%22%3A%22max%22%2C%22searchKey%22%3A%22searchKey%22%2C%22searchValue%22%3A%22searchValue%22%7D%5D' \\
-d 'selectionName=selection+name' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.ds.text.search')
request.add_api_param('keyWord', '\裙\子')
request.add_api_param('local', 'zh_CN')
request.add_api_param('countryCode', 'US')
request.add_api_param('categoryId', '349')
request.add_api_param('sortBy', 'min_price,asc')
request.add_api_param('pageSize', '20')
request.add_api_param('pageIndex', '1')
request.add_api_param('currency', 'USD')
request.add_api_param('searchExtend', '[{\\"min\\":\\"min\\",\\"max\\":\\"max\\",\\"searchKey\\":\\"searchKey\\",\\"searchValue\\":\\"searchValue\\"}]')
request.add_api_param('selectionName', 'selection name')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "msg": "message",
 "code": "0",
 "data": {
 "pageIndex": "pageIndex",
 "pageSize": "pageSize",
 "totalCount": "totalCount",
 "products": [
 {
 "productVideoUrl": "productVideoUrl",
 "originalPrice": "12.73",
 "originalPriceCurrency": "USD",
 "salePrice": "6.62",
 "discount": "48%",
 "itemMainPic": "itemMainPic",
 "title": "title",
 "type": "search",
 "originalPriceFormat": "originalPriceFormat",
 "score": "score",
 "itemId": "itemId",
 "targetSalePrice": "6.62",
 "cateId": "cateId",
 "targetOriginalPriceCurrency": "USD",
 "originMinPrice": "originMinPrice",
 "evaluateRate": "97.8%",
 "salePriceFormat": "salePriceFormat",
 "orders": "orders",
 "targetOriginalPrice": "12.73",
 "itemUrl": "itemUrl",
 "salePriceCurrency": "USD"
 }
 ]
 },
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `IllegalAccessToken` | IllegalAccessToken | AccessToken error, please check the accessToken |
