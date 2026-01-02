# Backend + ML Engine Integration Guide

## ✅ Updated Backend Functions

Your backend now has **TWO verification approaches**:

---

## **Approach 1: Get Embeddings Only (For ML Engine) ✅ NEW**

```python
from backend.verification import VerificationService

ver_service = VerificationService(master_key, pinata_api, pinata_secret)

# Just retrieve and decrypt - NO comparison
result = ver_service.get_stored_embeddings(user_address)

# Returns:
{
    "success": True,
    "embeddings": {
        "face_embedding": [256 floats],
        "voice_embedding": [80 floats],
        "doc_face_embedding": [256 floats]
    },
    "registered_at": "2026-01-02T...",
    "user_address": "0x..."
}

# Now send to ML engine for comparison
```

---

## **Approach 2: Full Verification with Built-in Comparison**

```python
# Backend does comparison (cosine similarity)
result = ver_service.verify_user(user_address, new_embeddings)

# Returns:
{
    "success": True,
    "verified": True/False,
    "similarities": {
        "face": 0.95,
        "voice": 0.92,
        "document": 0.94
    },
    "overall_score": 0.94
}
```

---

## **Your Integration Flow:**

### **Registration:**
```python
# 1. ML engine generates embeddings
embeddings = ml_engine.extract_features(face, voice, doc)

# 2. Backend encrypts and stores
from backend.registration import RegistrationService
reg_service = RegistrationService(...)
result = reg_service.register_user(user_address, embeddings)

# 3. Use result['identity_hash'] for blockchain
```

### **Verification (Your Way):**
```python
# 1. ML engine generates NEW embeddings
new_embeddings = ml_engine.extract_features(new_face, new_voice, new_doc)

# 2. Backend retrieves STORED embeddings
stored_result = ver_service.get_stored_embeddings(user_address)
stored_embeddings = stored_result['embeddings']

# 3. ML engine compares BOTH
comparison = ml_engine.compare(stored_embeddings, new_embeddings)

# 4. Return result
return {
    "verified": comparison.verified,
    "confidence": comparison.confidence,
    "scores": comparison.scores
}
```

---

## **What Backend Does:**

✅ Encryption/Decryption (AES-256-CBC)  
✅ IPFS upload/download  
✅ CID storage management  
✅ Retrieve stored embeddings  
❌ **NOT doing comparison** (ML engine's job)

---

## **What ML Engine Does:**

✅ Generate embeddings from raw data  
✅ Compare stored vs new embeddings  
✅ Return similarity scores  
✅ Determine if verified  
❌ **NOT handling encryption/storage** (backend's job)

---

## **Test It:**

```bash
python example_ml_integration.py
```

This shows how to retrieve embeddings without comparison.

---

## **Clean Separation:**

```
┌─────────────────┐
│   ML Engine     │ → Generates & Compares embeddings
└─────────────────┘
        ↕
┌─────────────────┐
│   Backend       │ → Encrypts, Stores, Retrieves
└─────────────────┘
        ↕
┌─────────────────┐
│   IPFS          │ → Decentralized storage
└─────────────────┘
        ↕
┌─────────────────┐
│   Blockchain    │ → Immutable records
└─────────────────┘
```

---

**Perfect! Now your backend just handles storage/encryption, and ML engine handles the comparison logic!** ✅

