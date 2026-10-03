# Category Mappings

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1374
- **Section**: Open Platform / Overseas Developers / Business API guide(Important) / Category
- **docId**: 1374
- **Author**: WB01077531
- **Last modified**: 2024-04-10 14:40:55
- **Views**: 3810

---

**How to do Category Mapping**

## **[aliexpress.solution.seller.category.tree.query](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.2df23b53h1DbYC#/api?cid=20897&path=aliexpress.solution.seller.category.tree.query&methodType=GET/POST)**

**Parameters:**

  1. parent category id
  2. Whether to filter out the categories which sellers do not have permissions.



**Response:**

  1. child categories under this parent category.



**Best practice:**

  1. passing 0 to fetch the level 1 categories.
  2. Call the API recursively untill the child post category is a leaf.(is_leaf_category = true)
  3. Only use leaf category for category mapping and posting products.
  4. filter_no_permission equals to false means returning whole the category tree (including categories that might not be authorised the seller), while true means only returning categories from the tree which the seller is authorised. The authorised category tree is a subset of the whole category tree. 
  5. Better to show both the authorised categories and non-authorised categories to the sellers and give reminders to sellers of categories with no permission, for them to directly apply in Aliexpress backend: 



**Sample Response:**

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
