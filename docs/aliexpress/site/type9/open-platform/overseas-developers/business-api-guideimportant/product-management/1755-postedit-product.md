# Post/Edit Product

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1755
- **Section**: Open Platform / Overseas Developers / Business API guide(Important) / Product Management
- **docId**: 1755
- **Author**: 伊忱
- **Last modified**: 2024-12-17 15:45:05
- **Views**: 2303

---

## **1\. Post a new product**

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_截屏2024-12-17 15.30.09_1734420922635__OfT5.png)

**Here are some details that developers may want to figure out before integration:**

### **1.1. aliexpress_category_id**

[aliexpress.solution.seller.category.tree.query](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2df23b53h1DbYC#/api?cid=20897&path=aliexpress.solution.seller.category.tree.query&methodType=GET/POST)

#### **1.1.1.****Parameters:**

  1. parent category id
  2. Whether to filter out the categories which sellers do not have permissions.



#### **1.1.2.****Response**

child categories under this parent category.

**Best practice:**

  1. passing 0 to fetch the level 1 categories.
  2. Call the API recursively untill the child post category is a leaf.(is_leaf_category = true)
  3. Only use leaf category for category mapping and posting products.
  4. filter_no_permission equals to false means returning whole the category tree (including categories that might not be authorised the seller), while true means only returning categories from the tree which the seller is authorised. The authorised category tree is a subset of the whole category tree. 
  5. Better to show both the authorised categories and non-authorised categories to the sellers and give reminders to sellers of categories with no permission, for them to directly apply in Aliexpress backend: 



Sample Response:

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_solution_seller_category_tree_query_response": {

"children_category_list": {

"category_info": [

{

"children_category_id": 100001205,

"is_leaf_category": false,

"level": 2,

"multi_language_names": "{\"hi\":\"?????? ??? ????? ????? ?? ????????\",\"de\":\"Handy Zubeh?r und Ersatzteile\",\"ru\":\"Аксессуары для мобильных телефонов\",\"ko\":\"?? ?? ???? ? ??\",\"pt\":\"Acessórios Do Telefone móvel & Parts\",\"in\":\"Aksesoris Ponsel & Parts\",\"en\":\"Mobile Phone Accessories\",\"it\":\"Accessori per cellulari\",\"fr\":\"Mobile Téléphone Accessoires et Pièces\",\"zh\":\"手机配件\",\"iw\":\"????? ???? ??????? & ?????\",\"es\":\"Accesorios\",\"ar\":\"?????? ??????? ??????????\",\"vi\":\"?i?n Tho?i di ??ng Ph? Ki?n & Ph? Tùng\",\"th\":\"????????????????????????????????\",\"ja\":\"携帯電話アクセサリー&パーツ\",\"tr\":\"Cep Telefonu Aksesuarlar?\",\"nl\":\"mobiele Telefoon Accessoires & Onderdelen\"}"

},

{

"children_category_id": 100001204,

"is_leaf_category": false,

"level": 2,

"multi_language_names": "{\"hi\":\"????? ?????\",\"de\":\"Kommunikationsger?te\",\"ru\":\"Оборудование для связи\",\"ko\":\"?? ??\",\"pt\":\"Equipamentos de comunica??o\",\"in\":\"Peralatan komunikasi\",\"en\":\"Communication Equipment\",\"it\":\"Apparecchiature di comunicazione\",\"fr\":\"?quipements de Communication\",\"zh\":\"通信设备\",\"iw\":\"???? ??????\",\"es\":\"Equipos de comunicación\",\"ar\":\"????? ?????????\",\"vi\":\"Thi?t b? th?ng tin liên l?c\",\"th\":\"??????? ??????????\",\"ja\":\"放送、通信設備\",\"tr\":\"?leti?im Ekipman?\",\"nl\":\"Communicatie Materiaal\"}"

},

{

"children_category_id": 5090301,

"is_leaf_category": true,

"level": 2,

"multi_language_names": "{\"hi\":\"?????? ???\",\"de\":\"Mobiltelefon\",\"ru\":\"Мобильные телефоны\",\"ko\":\"?? ??\",\"pt\":\"Telefonia\",\"in\":\"Ponsel\",\"en\":\"Mobile Phones\",\"it\":\"Telefoni cellulari\",\"fr\":\"Smartphones\",\"zh\":\"手机\",\"iw\":\"??????? ??????\",\"es\":\"Smartphones\",\"ar\":\"????? ??????\",\"vi\":\"?i?n tho?i di ??ng\",\"th\":\"??????????????\",\"ja\":\"携帯電話\",\"tr\":\"Cep Telefonu\",\"nl\":\"Mobiele telefoons\"}"

},

{

"children_category_id": 200380144,

"is_leaf_category": true,

"level": 2,

"multi_language_names": "{\"hi\":\"Wakie ???? ??????? ?? ????? ?????\",\"de\":\"Wakie Talkie Teile & Zubeh?r\",\"ru\":\"Детали и аксессуары для раций\",\"ko\":\"Wakie ??? ?? ? ????\",\"pt\":\"Wakie Talkie Pe?as & Acessórios\",\"in\":\"Wakie Talkie Parts & Aksesoris\",\"en\":\"Walkie Talkie Parts & Accessories\",\"it\":\"Parti & accessori per Walkie Talkie\",\"fr\":\"Wakie Walkie Pièces et Accessoires\",\"zh\":\"对讲机配附件\",\"iw\":\"??? Wakie ???? ????? ???????\",\"es\":\"Piezas y accesorios para walkie-talkies\",\"ar\":\"wakie ????? ???? ????????\",\"vi\":\"wakie ?àm & Ph? Ki?n\",\"th\":\"Wakie Talkie?????????????????????\",\"ja\":\"wakieトランシーバーパーツ&アクセサリー\",\"tr\":\"Telsiz Par?alar? ve Aksesuarlar?\",\"nl\":\"Wakie Talkie Onderdelen & Accessoires\"}"

},

{

"children_category_id": 50906,

"is_leaf_category": true,

"level": 2,

"multi_language_names": "{\"hi\":\"???? ????\",\"de\":\"Walkietalki\",\"ru\":\"Рация\",\"ko\":\"???\",\"pt\":\"Walkie-talkie\",\"in\":\"Walkie Talkie\",\"en\":\"Walkie Talkie\",\"it\":\"Walkie talkie\",\"fr\":\"Talkie Walkie\",\"zh\":\"对讲机\",\"iw\":\"????? ???\",\"es\":\"Walkie-talkies\",\"ar\":\"?????? ????????\",\"vi\":\"Walkie ?àm\",\"th\":\"??????????????????\",\"ja\":\"携帯無線\",\"tr\":\"El Telsizi\",\"nl\":\"walkie talkie\"}"

},

{

"children_category_id": 201084002,

"is_leaf_category": false,

"level": 2,

"multi_language_names": "{\"de\":\"Handy Teile\",\"ru\":\"Детали для мобильных телефонов\",\"ko\":\"Mobile Phone ?\",\"pt\":\"Pe?as de Telefone celular\",\"in\":\"Handphone\",\"en\":\"Mobile Phone Parts\",\"it\":\"Ricambi per cellulare\",\"fr\":\"Mobile Téléphone Pièces\",\"zh\":\"手机部件\",\"iw\":\"????? ???? ?????\",\"es\":\"Piezas de teléfonos móviles\",\"ar\":\"?????? ??????? ?????\",\"vi\":\"?i?n Tho?i di ??ng Các B? Ph?n\",\"th\":\"????????????????????\",\"ja\":\"携帯電話部品\",\"tr\":\"Cep Telefonu Par?alar?\",\"nl\":\"Mobiele Telefoon Onderdelen\"}"

}

]

},

"is_success": true,

"request_id": "pr4mjuj3eklw"

}

}

  


### **1.2. attribute_list && sku_attributes_list**

The attributes under a specific category in Aliexpress could be classified into two types: **sku attribute and general attribute**.

SKU attribute and general attribute appears in different parameters when [posting a product](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2df23b53h1DbYC#/api?cid=20904&path=aliexpress.solution.product.post&methodType=GET/POST). General attributes appears in attribute_list and sku attribute appears in sku_attribute_list

  


#### **1.2.1. sku_attributes_list**

The following picture shows how sku_attributes_list affects the front-end effect of a product. In the picture, "Bundle" and "Color" corresponds to the field "sku_attribute_name" of an element in "sku_attributes_list" , while "Bundle1", "Bundle2", "White", "Black" corresponds to the field "sku_attribute_value" of an element in "sku_attributes_list".

![](https://intranetproxy.alipay.com/skylark/lark/0/2021/jpeg/6510/1615884506972-3d97f6c2-2dcc-48e0-8ada-ebcb9cc5d12e.jpeg)

The value of "sku_attribute_name" and "sku_attribute_value" under a specific category could be obtained through [Query attribute info](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193487.0.0.372eee0c4lY802#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST). In the response of this API:

  1. sku = true means the specific attribute was a sku attribute, which could be set in the sku_attribute_list
  2. customized_name = true means the seller could use his own value for the field sku_attribute_value in product posting
  3. customized_pic = true means the seller could input a url representing the image for a specific sku in the field sku_image_url.



  


#### **1.2.2. attribute_list**

The following picture shows how attribute_list is displayed in the front-end of a product.

![](https://intranetproxy.alipay.com/skylark/lark/0/2021/jpeg/6510/1615884506971-7f567a19-e0bc-4b81-b166-91b226d253b0.jpeg)

As shown from the structure of attribute_list, there are four fields: attribute_name_id, attribute_value_id, attribute_name, attribute_value.

attribute_name_id and attribute_value_id could be also obtained through the API [Query attribute info](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2df23b53h1DbYC#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST).

In the response of the API [Query attribute info](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2df23b53h1DbYC#/api?cid=20897&path=aliexpress.category.redefining.getchildattributesresultbypostcateidandpath&methodType=GET/POST):

  1. sku = false means the specific attribute was a genral attribute, which could be set in the fields : aliexpress_attribute_name_id and aliexpress_attribute_value_id in attribute_list



attribute_name and attribute_value corresponds to merchant's customized attributes' names and values.

  


### 1.3. **Sample request for sku_info_list**

####   


####  1.3.1. **One product with one sku**

Some merchants would like to upload a product with just one sku, then the size of sku_info_list is 1.

Under this scenario, if the merchant has no willing to define sku_attributes_list, just leave it empty.

The following two examples both show how to post a product with just one sku:

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

....

"sku_info_list": [{

"price": "12.21",

"inventory": 99,

"sku_code": "789abc",

"sku_attributes_list": [{

"sku_attribute_name": "Color",

"sku_attribute_value": "red",

"sku_image_url": "https://upload.wikimedia.org/wikipedia/commons/b/b5/Winnersh_Meadows_Trees.jpg"

}]

}

]

...

}

Or leave sku_attributes_list empty

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

....

"sku_info_list": [{

"price": "12.21",

"inventory": 99,

"sku_code": "789abc"

}

]

...

}

####   


#### 1.3.2. **One product with multiple skus**

Some merchants would like to upload a product with multiple skus. For example, a T-shirt with multiple colors.

The following example shows how to post a product with multiple skus, based on the picture in section 2.1. (The size of sku_info_list is 4, corresponds to 2 dimensions of sku, which are Bundle and Color, each of which contains a set of 2 values.)

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

...

"sku_info_list": [{

"price": "174.42",

"inventory": 999,

"sku_code": "789abc",

"sku_attributes_list": [{

"sku_attribute_name": "Bundle",

"sku_attribute_value": "Bundle1"

},{

"sku_attribute_name": "Color",

"sku_attribute_value": "White"

}]

},

{

"price": "182.27",

"inventory": 999,

"skuCode": "123xyz",

"sku_attributes_list": [{

"sku_attribute_name": "Bundle",

"sku_attribute_value": "Bundle1"

},{

"sku_attribute_name": "Color",

"sku_attribute_value": "Black"

}]

},

{

"price": "190.99",

"inventory": 999,

"skuCode": "456abc",

"sku_attributes_list": [{

"sku_attribute_name": "Bundle",

"sku_attribute_value": "Bundle2"

},{

"sku_attribute_name": "Color",

"sku_attribute_value": "White"

}]

},

{

"price": "199.72",

"inventory": 999,

"skuCode": "456xyz",

"sku_attributes_list": [{

"sku_attribute_name": "Bundle",

"sku_attribute_value": "Bundle2"

},{

"sku_attribute_name": "Color",

"sku_attribute_value": "Black"

}]

}

]

...

}

###   


### 1.4. **main_image_urls_list sku_image_url**

The url in main_image_urls_list and sku_image_url should be an accessible link in the merchant's server, or could be obtained by uploading your images to your Aliexpress photobank by using [Upload image to photobank](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2df23b53h1DbYC#/api?cid=20894&path=aliexpress.photobank.redefining.uploadimageforsdk&methodType=GET/POST) before uploading products.

###   


### 1.5. **subject description language**

####   


####  1.5.1. **uploading using one language**

If the developer would like to upload the product using one language, please fill in: subject, description, language. After the product has been uploaded successfully, Aliexpress system will automatically translate subject and description to other languages. Then if the merchant would like to modify the subject and description of this product in other languages, please refer to [Edit subject or description](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2df23b53h1DbYC#/api?cid=20904&path=aliexpress.solution.product.edit&methodType=GET/POST)

Sample:

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"subject":"Versión Global Xiaomi Redmi Note 5 4 GB 64 GB Snapdragon 636 Octa Core Doble Cámara 12MP 4000 mAh Smartphone",

"description":"Versión Global Xiaomi Redmi Note 5 4 GB 64 GB Snapdragon 636 Octa Core Doble Cámara 12MP 4000 mAh Smartphone",

"language":"es"

}

####   


#### **1.5.2. uploading using multiple languages:**

If the developer would like to upload the product with multiple languages, please ignore subject and language and use fields: multi_language_subject_list and multi_language_description_list. The "language" field in the first level of the request parameters is still needed, which is used to indicate the "original" language used by the developer.

Sample:

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"language": "es",

"multi_language_description_list": [

{

"language": "es",

"web_detail": {

"version": "2.0.0",

"moduleList": [

{

"type": "html",

"html": {

"content": "<h1><font color=\"#b9b6cc\">test description web</font></h1>"

}

}

]

}

}

],

"multi_language_subject_list": [

{

"language": "es",

"subject": "Versión Global Xiaomi Redmi Note 5"

},

{

"language": "en",

"subject": "Global Version Xiaomi Note Redmi 5"

}

]

}

Please see [https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.1b2559b2bxYCzb&nodeId=27493&docId=118729#/?docId=1382](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.1b2559b2bxYCzb&nodeId=27493&docId=118729#/?docId=1382) for more details about how to set the field of multi_language_description_list

###   


### **1.6. Get Shipping Template id**

**[aliexpress.freight.redefining.listfreighttemplate](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2df23b53h1DbYC#/api?cid=20900&path=aliexpress.freight.redefining.listfreighttemplate&methodType=GET/POST)**

The API doesn't need request, and returns the list of shipping template.

Response Sample

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_freight_redefining_listfreighttemplate_response": {

"aeop_freight_template_d_t_o_list": {

"aeopfreighttemplatedtolist": [

{

"is_default": false,

"template_id": 1000,

"template_name": "Shipping Cost Template for New Sellers"

},

{

"is_default": false,

"template_id": 716381834,

"template_name": "TRlocal"

},

{

"is_default": true,

"template_id": 716259613,

"template_name": "freeshipping"

}

]

},

"result_success": true,

"request_id": "148n940kwijqn"

}

}

###   


### 1.7. Get Group ID (Optional)

**[aliexpress.product.productgroups.get](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2df23b53h1DbYC#/api?cid=20904&path=aliexpress.product.productgroups.get&methodType=GET/POST)**

The API needs no request, and returns all group ids.

Sample Response:

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"aliexpress_postproduct_redefining_getproductgrouplist_response": {

"result": {

"success": true,

"target_list": {

"aeop_ae_product_tree_group": [

{

"group_id": 515718164,

"group_name": "shoes"

},

{

"group_id": 515797686,

"group_name": "shirts"

}

]

},

"time_stamp": "2019-07-12 20:51:08"

},

"request_id": "u23jrigfk1io"

}

}

###   


### **1.8. Sample request for post_product_request**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"subject": "Headscarf Women",

"brand_name": "Esnone",

"service_policy_id": 0,

"aliexpress_category_id": 32005,

"sku_info_list": [{

"price": "12.21",

"discount_price":"9.99",

"inventory": 0,

"sku_attributes_list": [{

"sku_attribute_name": "Color",

"sku_attribute_value": "red",

"sku_image": "https://upload.wikimedia.org/wikipedia/commons/b/b5/Winnersh_Meadows_Trees.jpg"

},{

"sku_attribute_name": "US Size",

"sku_attribute_value": "2"

}],

"sku_code": "123abc"

}, {

"price": "12.21",

"inventory": 100,

"sku_attributes_list": [{

"sku_attribute_name": "Color",

"sku_attribute_value": "green",

"sku_image": "https://upload.wikimedia.org/wikipedia/commons/b/b5/Winnersh_Meadows_Trees.jpg"

},{

"sku_attribute_name": "US Size",

"sku_attribute_value": "2"

}],

"sku_code": "989abc"

}],

"inventory_deduction_strategy": "place_order_success",

"shipping_lead_time": 3,

"description": "Headscarf Women",

"freight_template_id": 1001857013, --> replace by the seller's freight template id

"package_width": 30,

"package_height": 20,

"package_length": 10,

"attribute_list": [{

"attribute_value": "Knee Length, --> seller customized attribute name

"attribute_name": "Dresses Length" --> seller customized attribute value

},{

"attribute_value_id": "349906", --> aliexpress attribute value id

"attribute_name_id": "200008911" --> aliexpress attribute name id

}],

"language": "es",

"main_image_urls_list": ["https://upload.wikimedia.org/wikipedia/commons/b/b5/Winnersh_Meadows_Trees.jpg"]

}

####   


## **2\. Edit a existed product**

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_截屏2024-12-17 15.43.19_1734421410386__YCKF.png)

**Basically the attributes and settings are the same as posting process, here is one example request for reference:**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"product_id":1005003235892239,

"sku_info_list":[

{

"price":"12.21",

"discount_price":"11.21",

"inventory":90,

"sku_attributes_list":[

{

"sku_attribute_name":"Color",

"sku_attribute_value":"blue",

"sku_image":"https://upload.wikimedia.org/wikipedia/commons/b/b5/Winnersh_Meadows_Trees.jpg"

}

],

"sku_code":"abc123"

},

{

"price":"12.21",

"inventory":100,

"sku_attributes_list":[

{

"sku_attribute_name":"Color",

"sku_attribute_value":"black",

"sku_image":"https://upload.wikimedia.org/wikipedia/commons/b/b5/Winnersh_Meadows_Trees.jpg"

}

],

"sku_code":"abc989"

}

],

"shipping_lead_time":3,

"multi_country_price_configuration":{

"price_type":"absolute",

"country_price_list":[

{

"sku_price_by_country_list":[

{

"sku_code":"abc123",

"value":"14"

},

{

"sku_code":"abc989",

"value":"13"

}

],

"ship_to_country":"FR"

},

{

"sku_price_by_country_list":[

{

"sku_code":"abc123",

"value":"17"

}

],

"ship_to_country":"ES"

},

{

"sku_price_by_country_list":[

{

"sku_code":"abc989",

"value":"18"

}

],

"ship_to_country":"RU"

}

]

},

"marketing_images":[

{

"image_type":2,

"image_url":"https://ae01.alicdn.com/kf/Hf5987123b00246699ac4f86795d59e636.jpg"

},

{

"image_type":1,

"image_url":"https://ae01.alicdn.com/kf/Hf632c473b88f49f98258812039ab0b7eg.jpg"

}

]

}
