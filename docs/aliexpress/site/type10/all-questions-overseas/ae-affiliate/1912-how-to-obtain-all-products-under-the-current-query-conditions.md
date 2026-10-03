# How to Obtain All Products Under the Current Query Conditions

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1912
- **Section**: All Questions (overseas) / AE-Affiliate
- **docId**: 1912
- **Author**: WB01077531
- **Last modified**: 2025-05-29 14:57:37
- **Views**: 794

---

According to the current pagination limit of API, each page can return a maximum of 50 products, and each invocation can have a maximum of 100 pages. A single query can obtain a maximum of 5000 products. 

Method: If you want to obtain all the products under the current query conditions, you need to reduce the number of products by limiting the price range so that each query result is less than 5000, and then conduct multiple queries to obtain the complete product list. Specific Steps: 

● Step 1: Input the query conditions and judge the number of products according to the total_record_count field returned by the interface. ○ If it is less than 5000, you can directly obtain all the product results by turning pages. ○ If it exceeds 5000, proceed to Step 2. 

● Step 2: Modify the query conditions, narrow the price range through the min_sale_price and max_sale_price fields, and then try to query again. Repeat this until the total_record_count < 5000\. 

● Step 3: Use the max_sale_price just now as the min_sale_price for a new round of query, and repeat the above steps until all the products are queried.

---

## 中文原文

According to the current pagination limit of API, each page can return a maximum of 50 products, and each invocation can have a maximum of 100 pages. A single query can obtain a maximum of 5000 products.

Method: If you want to obtain all the products under the current query conditions, you need to reduce the number of products by limiting the price range so that each query result is less than 5000, and then conduct multiple queries to obtain the complete product list. Specific Steps:

● Step 1: Input the query conditions and judge the number of products according to the total_record_count field returned by the interface. ○ If it is less than 5000, you can directly obtain all the product results by turning pages. ○ If it exceeds 5000, proceed to Step 2.

● Step 2: Modify the query conditions, narrow the price range through the min_sale_price and max_sale_price fields, and then try to query again. Repeat this until the total_record_count < 5000.

● Step 3: Use the max_sale_price just now as the min_sale_price for a new round of query, and repeat the above steps until all the products are queried.
