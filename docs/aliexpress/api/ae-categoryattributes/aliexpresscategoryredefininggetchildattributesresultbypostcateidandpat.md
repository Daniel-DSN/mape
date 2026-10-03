# Get child attributes of a post category's id

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Category&Attributes
- **docId**: 678

## Overview

Get child attributes by post category id(Mandatory) and parent attribute path(optional). 

- **Last modified**: 2022-04-07 16:12:52
- **Views**: 18059
- **Auth type**: 1
- **Path**: `aliexpress.category.redefining.getchildattributesresultbypostcateidandpath`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | no | If it is not passed, the data of the corresponding ordinary accounts of AE will be queried by default. For the channel seller accounts under different channels, please use the channel_seller_id (The channel seller id can be queried in this API: global.seller.relation.query). |
| `channel` | String | no | The channel (which can be queried in this API: global.seller.relation.query). |
| `locale` | String | no | Multilingual information corresponding to the attribute value text, like en_US. |
| `product_type` | String | no | The stocking types for one-stop-service products, which are effective when the channel_seller_id is passed as the ID of a one-stop-service seller. The enumeration values are as follows: 0 (domestic stocking), 1 (Just-in-Time (JIT) type), 2 (overseas stocking). Currently, the difference lies in that for values 0 and 1, there is no shipping origin attribute in the query results, while for value 2, the shipping origin attribute exists in the query results and it is a required field for overseas warehouse shipments. (Only for CN seller right now) |
| `param1` | Number | no | Leaf category ID. Obtain the category ID through the product. If only the category id is passed, the first-level attributes will be returned. |
| `param2` | String[] | no | Category sub-attribute path, which is composed of the category attribute IDs and category attribute value IDs of the upper layers of the sub-attribute. Refer to the example for the format, and separate multiple ones with commas. The second attribute is the sub-attribute of the value of the first attribute, the third attribute is the sub-attribute of the second attribute, and so on. If you need to return the sub-attributes corresponding to this category, you need to submit them together with the cateid. |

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
| `result` | Object | no | Item atrributes. The common attributes under each category can support adding custom attribute names and values. |
| `result.error_message` | String | no | Error Message |
| `result.error_code` | String | no | Error Code |
| `result.attributes` | Object[] | no | Attribute list |
| `result.attributes.support_enum_input` | Boolean | no | Does the current attribute support custom - enumerated - type attribute values? It is shown as "Please input or select from the list" on the web page. |
| `result.attributes.attribute_show_type_value` | String | no | Item attribute display styles. list_box: drop-down list; input: input box; input_int: input number; input_string: input text; check_box: multi-select box; radio: single-select; other; group_table: the check_box attribute contains sub-attributes; group_item: multi-select sub-attribute of check_box; unit: unit; interval: interval input box. |
| `result.attributes.customized_name` | Boolean | no | Whether the sales attributes of SKU can be customized with names, and whether the corresponding web page displays an input box. For example, it's likely to customize non-existent color values like "red123". |
| `result.attributes.customized_pic` | Boolean | no | Whether the sales attributes of SKU can have custom pictures and whether the page displays an upload button. For example, it's possible to upload pictures for the SKU's color attributes in the web backend.  |
| `result.attributes.id` | Number | no | Attribute id |
| `result.attributes.input_type` | String | no | Text input box attribute format: Text: STRING; Number: NUMBER. |
| `result.attributes.key_attribute` | Boolean | no | Is the key attribute for posting product? Filling in the key attributes can improve the product quality and boost conversion. |
| `result.attributes.names` | String | no | Attribute name |
| `result.attributes.required` | Boolean | no | Whether the Attribute is required for posting product |
| `result.attributes.sku` | Boolean | no | Whether the product-posting attribute is a sales attribute of the sku |
| `result.attributes.sku_style_value` | String | no | sku attribute presentation style (color swatch\|general) |
| `result.attributes.spec` | Number | no | Valid only if the current attribute is an SKU sales attribute, representing the SKU sales attribute page display sorting value: 1 to 6. (Recommended) |
| `result.attributes.units` | Object[] | no | Attribute unit |
| `result.attributes.units.rate` | String | no | Current attribute unit to standard attribute unit conversion ratio |
| `result.attributes.units.unit_name` | String | no | Unit name |
| `result.attributes.values` | Object[] | no | Attribute values |
| `result.attributes.values.af_id` | String | no | Model library related , model id. Use scenario details. https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.carmodel.update.product.carInfo&methodType=GET/POST |
| `result.attributes.values.attributes` | String[] | no | Attributes in next level |
| `result.attributes.values.id` | Number | no | Attribute id |
| `result.attributes.values.names` | String | no | Attribute name |
| `result.attributes.values.value_tags` | String | no | Attribute value tags |
| `result.attributes.values.has_sub_attr` | Boolean | no | Whether there are sub-attributes under this attribute value |
| `result.attributes.visible` | Boolean | no | Whether the attribute is visible or not. true: the page can be shown. false: the page is hidden please isv filter it out |
| `result.attributes.features` | String | no | The feature set of the class attribute. Because AE's category attributes have country-specific requirements, the corresponding value of AE_FEATURE_PRequireStrategy is the abbreviation of the country (comma-separated), which indicates which countries need to be required, e.g.: {"AE_FEATURE_ PRequireStrategy": ‘IT,RU,TR,CN,FR,ES’}. Currently supported features are AE_FEATURE_PRequireStrategy and AE_FEATURE_car_cascade_property. AE_FEATURE_car_cascade_property is a feature related to the car model library, please contact technical support if you need to use it. {"AE_FEATURE_sale-desc-prop": "1"} means sku desc property |
| `result.success` | Boolean | no | request is successful or not |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.category.redefining.getchildattributesresultbypostcateidandpath' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051596809' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=2671514005' \\
-d 'channel=AE_GLOBAL' \\
-d 'locale=en_US' \\
-d 'product_type=2' \\
-d 'param1=349' \\
-d 'param2=219%3D9441741844' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.category.redefining.getchildattributesresultbypostcateidandpath')
request.add_api_param('channel_seller_id', '2671514005')
request.add_api_param('channel', 'AE_GLOBAL')
request.add_api_param('locale', 'en_US')
request.add_api_param('product_type', '2')
request.add_api_param('param1', '349')
request.add_api_param('param2', '219=9441741844')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "error_message": "system error",
 "success": "true",
 "error_code": "system error",
 "attributes": [
 {
 "customized_name": "false",
 "visible": "true",
 "customized_pic": "false",
 "key_attribute": "false",
 "values": [
 {
 "af_id": "AU307933",
 "names": "{\\"en\\":\\"M501\\",\\"zh\\":\\"M501\\"}",
 "attributes": [],
 "id": "200091888",
 "has_sub_attr": "true",
 "value_tags": "{\\"sizeGroup\\":\\"us\\"}"
 }
 ],
 "input_type": "STRING",
 "sku_style_value": "COLOUR_ATLA",
 "units": [
 {
 "unit_name": "cm",
 "rate": "0"
 }
 ],
 "attribute_show_type_value": "list_box",
 "required": "false",
 "spec": "1",
 "features": "{\\"AE_FEATURE_car_cascade_property\\":\\"1\\"}",
 "names": "{\\"en\\":\\"ACT Model\\",\\"zh\\":\\"ACT型号\\"}",
 "support_enum_input": "false",
 "id": "200006215",
 "sku": "true"
 }
 ]
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
