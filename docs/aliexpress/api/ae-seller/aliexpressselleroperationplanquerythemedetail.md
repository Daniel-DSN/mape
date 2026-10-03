# query theme detail

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 7465

## Overview

query theme detail

- **Last modified**: 2026-07-02 09:45:27
- **Views**: 843
- **Auth type**: 1
- **Path**: `aliexpress.seller.operation.plan.queryThemeDetail`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | yes | channel seller id |
| `theme_id` | String | yes | theme id |
| `language` | String | no | language |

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
| `result.data` | Object | yes | data |
| `result.data.reason` | String[] | yes | reason |
| `result.data.plan_benefits` | String[] | yes | benefit |
| `result.data.lower_price` | String | yes | lower price |
| `result.data.effective_end_time` | Number | yes | end time |
| `result.data.theme_id` | String | yes | theme id |
| `result.data.memo` | String | yes | memo |
| `result.data.title` | String | yes | title |
| `result.data.display_features` | String[] | yes | display feature |
| `result.data.effective_start_time` | Number | yes | start time |
| `result.data.theme_category_path` | String | yes | category |
| `result.data.image_url_list` | String[] | yes | image |
| `result.data.product_properties_desc` | String | yes | properties |
| `result.data.upper_price` | String | yes | upper price |
| `result.data.currency` | String | yes | currency |
| `result.data.country_name` | String | yes | country |
| `result.data.id` | Number | yes | id |
| `result.data.hot_sell_score` | Number | yes | hot sell score |
| `result.err_code` | String | yes | err code |
| `result.success` | Boolean | yes | success |
| `result.err_message` | String | yes | err message |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.seller.operation.plan.queryThemeDetail' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051586924' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=2671514005' \\
-d 'theme_id=test123' \\
-d 'language=en_US' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.seller.operation.plan.queryThemeDetail')
request.add_api_param('channel_seller_id', '2671514005')
request.add_api_param('theme_id', 'test123')
request.add_api_param('language', 'en_US')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "reason": [
 "预测用户心智强，流量转化率高"
 ],
 "effective_start_time": "1781452800000",
 "effective_end_time": "1785309079000",
 "theme_id": "intent_20260514_eu2_27_0#32",
 "memo": "预测用户心智强，流量转化率高;近30天快速破0新品趋势;",
 "title": "daily室内训练鞋 防滑外底 侧向支撑 柔软热招中",
 "product_properties_desc": "类目:室内交叉训练鞋;场合:羽毛球/跳绳/健身/跑步;目标受众:女款;适用地形:室内地板/橡胶;闭合类型:系带款;鞋面材质:布艺/合成革;中底材质:EVA材质;产品特点:防滑耐磨，减震灵敏，透气轻盈;特征:透气;闭合类型:系带款",
 "image_url_list": [
 "https://img.alicdn.com/imgextra/i4/352469034/O1CN01DcoFig2GbdCs6cdiV_!!4611686018427379754-0-item_pic.jpg"
 ],
 "plan_benefits": [
 "发品绿通"
 ],
 "hot_sell_score": "0",
 "display_features": [
 "防滑 支撑 软弹"
 ],
 "lower_price": "199.9",
 "theme_category_path": "运动鞋服及包配\>运动鞋\>举重鞋,鞋子\>男鞋\>休闲运动鞋",
 "country_name": "德国",
 "currency": "USD",
 "id": "113589",
 "upper_price": "339.0"
 },
 "success": "true",
 "err_code": "null",
 "err_message": "null"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
