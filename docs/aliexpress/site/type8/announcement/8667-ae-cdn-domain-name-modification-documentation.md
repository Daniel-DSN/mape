# AE CDN Domain Name Modification Documentation

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=8667
- **Section**: announcement
- **docId**: 8667
- **Author**: WB01077531
- **Last modified**: 2026-08-05 17:13:56
- **Views**: 648

---

# 一、Background

Aliexpress Cloud has completely banned the use of the alicdn.com domain and will no longer issue certificates for it. The existing AE CDN domains ae01-ae05.alicdn.com will be decommissioned on 30 September, and you must switch entirely to the new domain ae-pic-a1.aliexpress-media.com. After 30 September, the ae01-ae05.alicdn.com domains will no longer be accessible.

Domains to be decommissioned:

ae01.alicdn.com

ae02.alicdn.com

ae03.alicdn.com

ae04.alicdn.com

ae05.alicdn.com

​  


For example:

The URLs for the following domains will no longer be accessible after 30 September

[https://ae01.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg](https://ae01.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg)

[https://ae02.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg](https://ae02.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg)

[https://ae03.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg](https://ae03.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg)

[https://ae04.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg](https://ae04.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg)

[https://ae05.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg](https://ae05.alicdn.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg)

Replace all domain names with ae-pic-a1.aliexpress-media.com; the resulting URLs will be as follows

[https://ae-pic-a1.aliexpress-media.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg](https://ae-pic-a1.aliexpress-media.com/kf/Sc3aa2368d3854d808a7ffff2a00f353b5.jpeg)

# 二、Scope

This includes, but is not limited to, the following scenarios:

  1. Products (main product images, detailed product images, etc.)
  2. Order snapshots (product images, etc.)
  3. Shop-related content (profile pictures, background images, etc.)
  4. Marketing-related content (merchant marketing images, etc.)
  5. ... (All scenarios involving image URLs)



# 三、Modification Plan

## Option 1

If the data volume is not large, you can simply update the existing data in the database by replacing ‘ae01-ae05.alicdn.com’ with ‘ae-pic-a1.aliexpress-media.com’.

## Option 2

After reading the database, replace all domain names before the API returns a response

​  


Sample code

---

## 中文原文

AE CDN Domain Name Modification Documentation
