# 🛡️ Phase 5: Rules Engine - Complete Guide

**Status:** ✅ Ready  
**Port:** 8003  
**Prerequisites:** Phase 1-4 running

---

## 🎯 What Does the Rules Engine Do?

The Rules Engine is the **safety guardian** of your yard. It enforces critical rules before any decision is made.

### **Critical Rules (MUST NOT violate):**
- 🔥 **Hazmat Segregation:** HAZMAT can only go in HAZMAT zones
- ⚡ **Reefer Power:** Reefers MUST have power supply
- ⚖️ **Weight Limits:** Container can't exceed block/equipment capacity
- 📦 **Block Capacity:** Can't store in full blocks

### **Warnings (can proceed, but not optimal):**
- Block is >95% full
- Equipment battery/fuel <20%

---

## 🚀 Quick Start

```bash
cd ~/Desktop/work/atyard
bash scripts/start_rules_engine.sh
```

---

## 🧪 Test Examples

See full examples in the comprehensive guide above.

**Phase 5 Complete!** 🛡️
