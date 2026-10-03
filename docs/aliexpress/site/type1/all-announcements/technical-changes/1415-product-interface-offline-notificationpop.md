# Product interface offline notification（POP）

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1415
- **Section**: All Announcements / Technical Changes
- **docId**: 1415
- **Author**: WB01459628
- **Last modified**: 2023-09-22 17:37:13
- **Views**: 6776

---

This announcement is only applicable to Chinese developers , Chinese developers please switch to Chinese to view, overseas developers please ignore this announcement.

---

## 中文原文

**涉及接口：** aliexpress.postproduct.redefining.editproductcidattidsku （编辑产品类目、属性、sku）

**API文档链接：** 为避免新接入调用，该接口已在文档中隐藏

  


**背景说明：** 由于接口aliexpress.postproduct.redefining.editproductcidattidsku 目前存在调用导致商品详描缺失的问题，该接口将不再提供使用，请各位及时排查并替换使用了这个接口的功能，平台将在10月10日对该接口做限流停用动作。后续将不再提供sku的部分编辑API，可以调用商品全量编辑接口新增sku和商品属性：[aliexpress.offer.product.edit](https://open.aliexpress.com/doc/api.htm#/api?cid=20904&path=aliexpress.offer.product.edit&methodType=GET/POST)。
