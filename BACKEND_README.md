# Backend Integration Guide

## 🎉 Backend Created Successfully!

Your biometric identity backend has been created with the following structure:

```
ai_blockchain_integration/
├── backend/
│   ├── __init__.py              ✅ Package init
│   ├── encryption.py            ✅ AES-256-CBC encryption
│   ├── ipfs_client.py           ✅ Pinata IPFS integration
│   ├── storage.py               ✅ JSON file management
│   ├── registration.py          ✅ Complete registration flow
│   └── verification.py          ✅ Complete verification flow
│
├── .env.example                 ✅ Environment template
├── backend_requirements.txt     ✅ Python dependencies
├── test_backend.py              ✅ Test script
└── .gitignore                   ✅ Updated (protects secrets)
```

---

## 📋 Setup Instructions

### Step 1: Install Dependencies

```bash
pip install -r backend_requirements.txt
```

### Step 2: Configure Environment

1. Create `.env` file from template:
   ```bash
   cp .env.example .env
   ```

2. Get Pinata API keys from: https://app.pinata.cloud/keys

3. Edit `.env` and add your credentials:
   ```
   PINATA_API_KEY=your_key_here
   PINATA_SECRET=your_secret_here
   ```

4. Generate master encryption key (or let test script do it):
   ```python
   python -c "from backend.encryption import BiometricEncryption; print(BiometricEncryption.generate_master_key())"
   ```
   Add to `.env`:
   ```
   MASTER_ENCRYPTION_KEY=generated_64_char_key
   ```

### Step 3: Test Backend

```bash
python test_backend.py
```

This will:
- ✅ Generate master key if needed
- ✅ Test encryption (2368 bytes → 144 AES blocks)
- ✅ Upload to IPFS
- ✅ Store CID in JSON
- ✅ Test verification flow

---

## 🔗 Integration with Your ML Code

### Option 1: Direct Integration in app.py

```python
# In your app.py
from backend.registration import RegistrationService
from backend.verification import VerificationService
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize services
reg_service = RegistrationService(
    os.getenv('MASTER_ENCRYPTION_KEY'),
    os.getenv('PINATA_API_KEY'),
    os.getenv('PINATA_SECRET')
)

ver_service = VerificationService(
    os.getenv('MASTER_ENCRYPTION_KEY'),
    os.getenv('PINATA_API_KEY'),
    os.getenv('PINATA_SECRET')
)

@app.route('/api/register', methods=['POST'])
def register():
    # Get embeddings from your ML model
    embeddings = {
        "face_embedding": your_ml_model.get_face_embedding(face_image),
        "voice_embedding": your_ml_model.get_voice_embedding(voice_audio),
        "doc_face_embedding": your_ml_model.get_doc_embedding(doc_image)
    }
    
    user_address = request.json['user_address']
    
    # Register user
    result = reg_service.register_user(user_address, embeddings)
    
    if result['success']:
        # Now call your blockchain contract with result['identity_hash']
        return jsonify(result), 200
    else:
        return jsonify(result), 400

@app.route('/api/verify', methods=['POST'])
def verify():
    # Get new embeddings from ML model
    new_embeddings = {
        "face_embedding": your_ml_model.get_face_embedding(face_image),
        "voice_embedding": your_ml_model.get_voice_embedding(voice_audio),
        "doc_face_embedding": your_ml_model.get_doc_embedding(doc_image)
    }
    
    user_address = request.json['user_address']
    
    # Verify user
    result = ver_service.verify_user(user_address, new_embeddings)
    
    return jsonify(result), 200
```

---

## 📊 Data Flow

### Registration:
```
Your ML Model → Embeddings (592D) 
    ↓
backend/registration.py → Encrypt (AES-256-CBC)
    ↓
IPFS (Pinata) → Get CID
    ↓
user_mappings.json → Store {address: CID, IV}
    ↓
Generate SHA256(CID) → For blockchain
```

### Verification:
```
user_mappings.json → Get CID + IV
    ↓
IPFS → Download encrypted data
    ↓
backend/verification.py → Decrypt
    ↓
Compare with new embeddings → Similarity score
    ↓
Return verified: true/false
```

---

## 🔐 Security Features

✅ **AES-256-CBC Encryption**
- 144 blocks for 2368-byte embeddings
- Unique IV per user
- Master key in .env (never committed)

✅ **IPFS Storage**
- Encrypted data only (raw embeddings never public)
- Permanent, decentralized storage
- CID serves as immutable reference

✅ **JSON Storage**
- Protected by .gitignore
- File locking prevents concurrent write issues
- Automatic backup functionality

✅ **Blockchain Ready**
- Only hash goes on chain (32 bytes)
- CID never exposed publicly
- Full audit trail

---

## 📝 Next Steps

1. ✅ Test backend: `python test_backend.py`
2. Install ML model dependencies from your existing `requirements.txt`
3. Integrate registration/verification into your Flask routes
4. Connect to your blockchain contract
5. Test end-to-end flow

---

## 🐛 Troubleshooting

**Error: "No module named 'Crypto'"**
```bash
pip install pycryptodome
```

**Error: "Pinata authentication failed"**
- Check API keys in .env
- Test: python -c "from backend.ipfs_client import IPFSClient; import os; from dotenv import load_dotenv; load_dotenv(); c = IPFSClient(os.getenv('PINATA_API_KEY'), os.getenv('PINATA_SECRET')); c.test_connection()"

**Error: "User already registered"**
- Delete user_mappings.json to reset
- Or delete specific user in storage

---

## 📧 Architecture Summary for Professor

**Encryption:** AES-256-CBC (144 blocks for 2368 bytes)  
**Key Storage:** .env file (master key, not per-file for MVP)  
**CID Storage:** JSON file (local, not on blockchain)  
**Blockchain:** Only SHA256(CID) stored (32 bytes)  
**Verification:** Cosine similarity on decrypted embeddings  
**Security:** Multi-layer (encryption + decentralization + immutability)

All files created. Ready to integrate! 🚀

