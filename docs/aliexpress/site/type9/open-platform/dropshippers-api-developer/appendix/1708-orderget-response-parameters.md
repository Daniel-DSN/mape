# Order.get Response Parameters

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1708
- **Section**: Open Platform / DropShippers API Developer / Appendix
- **docId**: 1708
- **Author**: WB01227502
- **Last modified**: 2024-11-06 17:17:43
- **Views**: 2312

---

# order_status

  


status| code  
---|---  
Order placed successfully| PLACE_ORDER_SUCCESS  
Payment processing| PAYMENT_PROCESSING  
Waiting for seller to confirm amount| WAIT_SELLER_EXAMINE_MONEY  
Risk control in progress| RISK_CONTROL  
Ongoing risk control| RISK_CONTROL_HOLD  
Waiting for seller to ship| WAIT_SELLER_SEND_GOODS  
Partial shipment| SELLER_PART_SEND_GOODS  
Waiting for buyer to receive goods| WAIT_BUYER_ACCEPT_GOODS  
Order completed (confirm receipt/close order)| FINISH  
Cancel order| IN_CANCEL  
Waiting for group formation| WAIT_GROUP  
Waiting to supplement shipping address| WAIT_COMPLETE_ADDRESS  
  
  


# logistics_status

  


  


PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

DEFAULT,

WAIT_SELLER_SEND_GOODS,

SELLER_SEND_PART_GOODS,

SELLER_SEND_GOODS,

BUYER_ACCEPT_GOODS,

NO_LOGISTICS;
