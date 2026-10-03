# Operate products in batch action

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1757
- **Section**: Open Platform / Overseas Developers / Business API guide(Important) / Product Management
- **docId**: 1757
- **Author**: 伊忱
- **Last modified**: 2024-12-17 15:53:24
- **Views**: 2046

---

# **Operate products with batch api**

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_截屏2024-12-17 15.51.04_1734421875116__Tbv3.png)

## **API List**

  


API| Link  
---|---  
aliexpress.solution.product.list.get| https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.613b3b531P6afi#/api?cid=20904&path=aliexpress.solution.product.list.get&methodType=GET/POST  
aliexpress.solution.product.info.get| https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.613b3b531P6afi#/api?cid=20904&path=aliexpress.solution.product.info.get&methodType=GET/POST  
aliexpress.solution.batch.product.price.update| https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.613b3b531P6afi#/api?cid=20904&path=aliexpress.solution.batch.product.price.update&methodType=GET/POST  
aliexpress.solution.batch.product.delete| https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.613b3b531P6afi#/api?cid=20904&path=aliexpress.solution.batch.product.delete&methodType=GET/POST  
aliexpress.solution.batch.product.inventory.update| https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.613b3b531P6afi#/api?cid=20904&path=aliexpress.solution.batch.product.inventory.update&methodType=GET/POST  
  
  


  


### **Request Reference:**

PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

// update prices

{

"product_id": 1005003120048613,

"multi_country_price_configuration": {

"price_type": "absolute",

"country_price_list": [

{

"sku_price_by_country_list": [

{

"price": "15",

"discount_price": "13.99",

"sku_code": "abc123"

}

],

"ship_to_country": "FR"

}

]

},

"multiple_sku_update_list": [

{

"price": "19.99",

"discount_price": "14.99",

"sku_code": "abc123"

}

]

}

  


//update inventory

{

"product_id":1005003120048613,

"multiple_sku_update_list":[

{

"inventory":5,

"sku_code":"abc123"

}

]

}
