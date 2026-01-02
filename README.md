# Biometric Encryption & Storage Backend

Backend module for DID++ project - handles encryption, IPFS storage, and data management.

## 🎯 What This Module Does

- ✅ AES-256-CBC encryption of biometric embeddings
- ✅ IPFS upload/download via Pinata
- ✅ JSON-based CID storage management
- ✅ Registration and retrieval flows
- ✅ Blockchain hash generation

## 📦 Installation

pip install -r backend_requirements.txt## 🔧 Setup

# Create .env file with:
MASTER_ENCRYPTION_KEY=your_key
PINATA_API_KEY=your_key
PINATA_SECRET=your_secret## 🚀 Usage

### Registration
from backend.registration import RegistrationService

reg_service = RegistrationService(master_key, pinata_api, pinata_secret)
result = reg_service.register_user(user_address, embeddings)

# Use result['blockchain_payload'] for blockchain### Retrieval
from backend.verification import VerificationService

ver_service = VerificationService(master_key, pinata_api, pinata_secret)
stored = ver_service.get_stored_embeddings(user_address)

# Send stored['embeddings'] to ML engine for comparison## 📂 Structure
