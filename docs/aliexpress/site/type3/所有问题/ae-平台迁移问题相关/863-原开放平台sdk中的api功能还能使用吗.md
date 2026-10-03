# 原开放平台SDK中的API功能还能使用吗？

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=863
- **Section**: 所有问题 / AE-平台迁移问题相关
- **docId**: 863
- **Author**: 钱冯婷
- **Last modified**: 2022-05-19 17:21:07
- **Views**: 581

---

原开放平台SDK中的API功能还能使用吗？

  


  


答：对于原开放平台存量的API原数据，已经完成了到新平台的全量迁移，同时新平台也新增了新的API功能（包括新增API及存量API的升级）。

如果ISV不需要使用这些新平台配置的增量API能力，可以继续使用原开放平台的SDK，但是由于服务环境的改变，需要将原开放平台SDK中的调用url更替为：https://api-sg.aliexpress.com/sync（若ISV为发布应用到服务市场，走商家购买授权的方式, 则仅授权相关域名不变）。

如果是下载了新开放平台SDK，调用方式详见：https://open.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.ce607dc9JVkBno&nodeId=27493&docId=118729#/?docId=638
