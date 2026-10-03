# 半托管发品支持by国家加入-isv技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=6139
- **Section**: All Announcements
- **docId**: 6139
- **Author**: WB607948
- **Last modified**: 2026-04-29 15:04:00
- **Views**: 3767

---

# 1、业务背景和价值

### **背景：**

**行业策略决定POP的商品应转尽转半托**

  1. 加入半托统一满包邮服务，用户体验更友好



### **现状：**

  1. 加入半托默认勾选所有国家且禁编，不支持商家自定义设置，只能全部选择加入后再进行退出



### **优化后：**

  1. 加入半托定向支持勾选，引导进半托。



# 2、时间节奏

2.1、项目范围：跨境半托管

2.2、AE卖家工作台上线时间：4月14日

2.3、ISV灰测逻辑：允许ISV自由测试

2.4、API上线时间（ISV可以正式调用的时间）：4月14日

2.5、期望isv开发完成时间：5月30日

2.6、ISV不改造对商家的具体影响：影响商家体验

# 3、API及改动点

## 3.1业务流程图/卖家工作台DEMO

商家后台允许半托管加入国家自由勾选

  


![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1777446081913__IspB.png)

## 3.2API介绍

  


**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
**1**|  半托管商品新发第二段提交| aliexpress.pop.choice.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193535.0.0.384059b2D81hiC#/api?cid=21439&path=aliexpress.pop.choice.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193535.0.0.384059b2D81hiC#/api?cid=21439&path=aliexpress.pop.choice.product.post&methodType=GET/POST)| **原逻辑：** 半托管商品新发校验加入国家（joined_country_list）必须包含所有半托管国家，否则会报错（joined_country_list not matched）**改动后逻辑：** 去掉新发品必须包含所有半托管国家（joined_country_list）的校验，可自行选择加入国家

---

## 中文原文

# 1、业务背景和价值

### **背景：**

**行业策略决定POP的商品应转尽转半托**

  1. 加入半托统一满包邮服务，用户体验更友好



### **现状：**

  1. 加入半托默认勾选所有国家且禁编，不支持商家自定义设置，只能全部选择加入后再进行退出



### **优化后：**

  1. 加入半托定向支持勾选，引导进半托。



# 2、时间节奏

2.1、项目范围：跨境半托管

2.2、AE卖家工作台上线时间：4月14日

2.3、ISV灰测逻辑：允许ISV自由测试

2.4、API上线时间（ISV可以正式调用的时间）：4月14日

2.5、期望isv开发完成时间：5月30日

2.6、ISV不改造对商家的具体影响：影响发品效率

# 3、API及改动点

## 3.1业务流程图/卖家工作台DEMO

商家后台允许半托管加入国家自由勾选，ISV伙伴可参考商家后台样式进行改造。

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1777446081913__IspB.png)

## 3.2API介绍

  


**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
**1**|  半托管商品新发第二段提交| aliexpress.pop.choice.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193535.0.0.384059b2D81hiC#/api?cid=21439&path=aliexpress.pop.choice.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193535.0.0.384059b2D81hiC#/api?cid=21439&path=aliexpress.pop.choice.product.post&methodType=GET/POST)| **原逻辑：** 半托管商品新发校验加入国家（joined_country_list）必须包含所有半托管国家，否则会报错（joined_country_list not matched）**改动后逻辑：** 去掉新发品必须包含所有半托管国家（joined_country_list）的校验，可自行选择加入国家
