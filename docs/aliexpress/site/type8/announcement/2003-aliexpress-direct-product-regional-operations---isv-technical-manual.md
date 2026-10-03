# AliExpress Direct Product Regional Operations - ISV Technical Manual

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=2003
- **Section**: announcement
- **docId**: 2003
- **Author**: WB01077531
- **Last modified**: 2025-12-18 15:14:15
- **Views**: 988

---

### 1\. Business Background and Value

  1. To improve platform fulfillment efficiency and consumer experience, the platform plans to launch **localized operations in the EU region starting in January**. Based on logistics capabilities, the EU has been divided into **three regions** , and only orders where both the **shipping country and delivery country are within the same region** will be considered as **local fulfillment** , thereby qualifying for local benefits.
  2. _(Note: The original shipping and delivery capability ranges remain unchanged; however, non-local fulfillments will not enjoy local benefits.)_
  3. **Local Benefits Include:**
  4. Orders shipped and delivered within the same region will receive the **"Local+" label** , indicating faster delivery times and better service through localized shipping.
  5. Only products shipped from and delivered to within the same region are eligible to join the **"Local Explosion Day" event**. Once enrolled, these items will benefit from:
  6. Aggregated search and recommendation traffic,
  7. Platform priority subsidies,
  8. Automatic inclusion in relevant marketing scenarios.
  9. These combined efforts aim to quickly drive high volumes of traffic to featured listings, effectively boosting sales and conversion rates.
  10. **Impact on Sellers:**
  11. Sellers need to stock inventory across multiple regional warehouses according to the defined zones to ensure that orders can be fulfilled locally.
  12. The platform offers sellers multi-hub warehouse options and recommends stocking goods accordingly.
  13. When creating new products, each item must have **only one designated shipping location**.



### 2\. Timeline

  1. **2.1 Scope:** AliExpress Direct 
  2. **2.2 AE Seller Workbench Launch Date:** December 23, 2025
  3. **2.3 API Availability:** APIs remain callable at all times, but now include additional validation logic.
  4. **2.4 Impact if ISVs Do Not Update:**
  5. Starting **January 6, 2026** , if an ISV attempts to publish a product with two or more shipping locations, the platform will block the listing and return an error.
  6. Additionally, any newly published products cannot add extra shipping locations during future edits—they must maintain **one product = one shipping location**.
  7. **2.5 Recommended Changes by ISVs:**
  8. Refer to the AE workbench’s shipping location selection page, which allows sellers to select **only one shipping location per product**.
  9. **2.6 Detailed Information on Regional Zones and Localized Benefits**



![](https://intranetproxy.alipay.com/skylark/lark/0/2025/png/21756395/1766041927046-24de14ce-fb37-447d-a81b-230494203569.png)

###  3\. APIs and Modification Points

#### 3.1 API Overview

**No.**| **API Name**| **Path**| **URL**  
---|---|---|---  
1| Overseas Managed Product Posting| `aliexpress.local.service.product.post`| [Link](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193495.0.0.70ab6ec6SQhAgX#/api?cid=21449&path=aliexpress.local.service.product.post&methodType=GET/POST)  
2| Overseas Managed Product Editing| `aliexpress.local.service.product.edit`| [Link](https://openservice.aliexpress.com/doc/api.htm?spm=a2o9m.11193495.0.0.70ab6ec6SQhAgX#/api?cid=21449&path=aliexpress.local.service.product.edit&methodType=GET/POST)  
  
**API Validation Logic Added:**

The API now includes validation logic using the field path `local_service_product_dto -> product_sku_list -> sku_property_list` to transmit sales attributes such as **shipping location**.

Starting from **January 6, 2026** , the system will **no longer allow a single product to have multiple distinct shipping location attribute values**.

---

## 中文原文

AliExpress Direct Product Regional Operations - ISV Technical Manual
