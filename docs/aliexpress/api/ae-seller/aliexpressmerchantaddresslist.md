# query address list

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 1233

## Overview

query address list

- **Last modified**: 2023-02-21 12:17:18
- **Views**: 5007
- **Auth type**: 1
- **Path**: `aliexpress.merchant.Address.list`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param` | Object | yes | 请求参数 |
| `param.channel_seller_id` | Number | yes |  请输入全托管店铺的id。 渠道seller id （可以在这个API中查询：global.seller.relation.query）， 请使用 business_type = ONE_STOP_SERVICE 的全托管店铺 channel_seller_id |
| `param.country_code` | String | no |  Please enter the country iso code |
| `param.language` | String | no | language,default zh_CN |
| `param.address_types` | String[] | yes | 地址类型：SALESRETURN（退货地址），WAREHOUSE（发货地址） |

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
| `result` | Object | yes | 返回结果 |
| `result.success` | Boolean | yes | 调用结果 |
| `result.error_message` | String | yes | 异常信息 |
| `result.error_code` | String | yes | 异常code |
| `result.address_list` | Object[] | yes | 地址列表 |
| `result.address_list.area_code` | String | no | 区域编码：例如 330110 |
| `result.address_list.area` | String | no | 区域 。余杭区 |
| `result.address_list.country` | String | yes | 国家 |
| `result.address_list.street_address` | String | yes | 城市街道 地址：浙江省,杭州市,余杭区 |
| `result.address_list.country_iso_code` | String | yes | 国家编码 |
| `result.address_list.city` | String | yes | 城市，杭州市  |
| `result.address_list.address_type` | String | yes | 地址类型：SALESRETURN（退货地址），WAREHOUSE（发货地址） |
| `result.address_list.contact` | Object | yes | 联系人信息 |
| `result.address_list.contact.phone` | String | yes | 手机 |
| `result.address_list.contact.contact_name` | String | yes | 姓名 |
| `result.address_list.contact.mobile` | String | yes | 电话号 |
| `result.address_list.postcode` | String | yes | 邮编 |
| `result.address_list.detail_address` | String | yes | 详细地址 |
| `result.address_list.default_address` | Boolean | yes | 是否是默认地址 |
| `result.address_list.location_id` | String | no | 地址树最低一级的编码。可能是区可能是县的id  |
| `result.address_list.prov_code` | String | no | 省或洲编码 |
| `result.address_list.prov` | String | no | 省 浙江省 |
| `result.address_list.city_code` | String | no | 城市编码  |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.merchant.Address.list' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051584718' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param=%7B%22country_code%22%3A%22CN%22%2C%22address_types%22%3A%5B%22WAREHOUSE%22%2C%22WAREHOUSE%22%5D%2C%22channel_seller_id%22%3A%221234%22%2C%22language%22%3A%22zh_CN%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.merchant.Address.list')
request.add_api_param('param', '{\\"country_code\\":\\"CN\\",\\"address_types\\":[\\"WAREHOUSE\\",\\"WAREHOUSE\\"],\\"channel_seller_id\\":\\"1234\\",\\"language\\":\\"zh_CN\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "null",
 "address_list": [
 {
 "area": "余杭区",
 "country": "中国",
 "street_address": "浙江省,杭州市,余杭区",
 "address_type": "SALESRETURN",
 "city": "杭州市",
 "detail_address": "揽收详细地址",
 "area_code": "330110",
 "postcode": "012121",
 "city_code": "330100",
 "prov_code": "330000",
 "location_id": "123",
 "country_iso_code": "CN",
 "default_address": "true",
 "contact": {
 "contact_name": "张三",
 "phone": "13800138000",
 "mobile": "null"
 },
 "prov": "浙江省"
 }
 ],
 "success": "true",
 "error_code": "null"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
