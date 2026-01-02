"""
Registration Flow
Complete flow for registering user biometric identity
"""

import os
import hashlib
from datetime import datetime
from .encryption import BiometricEncryption
from .ipfs_client import IPFSClient
from .storage import UserStorage


class RegistrationService:
    """
    Handles complete registration flow:
    1. Encrypt embeddings
    2. Upload to IPFS
    3. Store CID mapping
    4. Generate blockchain hash
    """
    
    def __init__(self, master_key, pinata_api_key, pinata_secret, storage_file="user_mappings.json"):
        """
        Initialize registration service
        
        Args:
            master_key (str): Master encryption key (64 hex characters)
            pinata_api_key (str): Pinata API key
            pinata_secret (str): Pinata secret key
            storage_file (str): Path to JSON storage file
        """
        self.encryptor = BiometricEncryption(master_key)
        self.ipfs_client = IPFSClient(pinata_api_key, pinata_secret)
        self.storage = UserStorage(storage_file)
    
    def register_user(self, user_address, embeddings_dict):
        """
        Complete registration flow
        
        Args:
            user_address (str): Ethereum address (0x...)
            embeddings_dict (dict): Dictionary with embeddings
                {
                    "face_embedding": [256 floats],
                    "voice_embedding": [80 floats],
                    "doc_face_embedding": [256 floats]
                }
        
        Returns:
            dict: Registration result
                {
                    "success": bool,
                    "encrypted_cid": str,
                    "iv": str,
                    "identity_hash": str,
                    "blockchain_payload": dict
                }
        """
        try:
            print(f"\n{'='*60}")
            print(f"🔐 REGISTRATION STARTED")
            print(f"{'='*60}")
            print(f"User: {user_address}")
            
            # Check if user already registered
            if self.storage.user_exists(user_address):
                return {
                    "success": False,
                    "error": "User already registered"
                }
            
            # Step 1: Add metadata to embeddings
            print(f"\n📋 Step 1: Preparing embeddings...")
            embeddings_with_metadata = {
                **embeddings_dict,
                "user_address": user_address,
                "timestamp": datetime.now().isoformat(),
                "action": "REGISTRATION"
            }
            
            # Calculate size info
            size_info = self.encryptor.calculate_encrypted_size(embeddings_with_metadata)
            print(f"   Original size: {size_info['original_size']} bytes")
            print(f"   Blocks needed: {size_info['blocks_needed']}")
            
            # Step 2: Encrypt embeddings
            print(f"\n🔒 Step 2: Encrypting embeddings...")
            encrypted_data, iv = self.encryptor.encrypt_embeddings(embeddings_with_metadata)
            print(f"   Encrypted size: {len(encrypted_data)} bytes")
            print(f"   IV generated: {iv[:16]}...")
            
            # Step 3: Upload to IPFS
            print(f"\n☁️  Step 3: Uploading to IPFS...")
            encrypted_cid = self.ipfs_client.upload_encrypted_data(
                encrypted_data,
                filename=f"biometric_{user_address[:10]}.enc"
            )
            print(f"   CID: {encrypted_cid}")
            
            # Step 4: Store mapping in JSON
            print(f"\n💾 Step 4: Storing CID mapping...")
            success = self.storage.store_user_mapping(user_address, encrypted_cid, iv)
            
            if not success:
                return {
                    "success": False,
                    "error": "Failed to store mapping"
                }
            
            # Step 5: Generate identity hash for blockchain
            print(f"\n#️⃣  Step 5: Generating identity hash...")
            identity_hash = self._generate_identity_hash(encrypted_cid)
            print(f"   Identity hash: {identity_hash}")
            
            # Prepare blockchain payload
            blockchain_payload = {
                "did": f"did:ethr:{user_address}",
                "identity_hash": identity_hash,
                "timestamp": datetime.now().isoformat()
            }
            
            print(f"\n{'='*60}")
            print(f"✅ REGISTRATION COMPLETED")
            print(f"{'='*60}")
            
            return {
                "success": True,
                "encrypted_cid": encrypted_cid,
                "iv": iv,
                "identity_hash": identity_hash,
                "blockchain_payload": blockchain_payload,
                "ipfs_url": self.ipfs_client.get_ipfs_url(encrypted_cid)
            }
            
        except Exception as e:
            print(f"\n❌ Registration failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _generate_identity_hash(self, encrypted_cid):
        """
        Generate SHA-256 hash of CID for blockchain storage
        
        Args:
            encrypted_cid (str): IPFS CID
        
        Returns:
            str: Hex string of hash (with 0x prefix)
        """
        hash_bytes = hashlib.sha256(encrypted_cid.encode('utf-8')).digest()
        return "0x" + hash_bytes.hex()
    
    def get_registration_status(self, user_address):
        """
        Check if user is registered
        
        Args:
            user_address (str): Ethereum address
        
        Returns:
            dict: Status information
        """
        exists = self.storage.user_exists(user_address)
        
        if exists:
            user_data = self.storage.get_user_mapping(user_address)
            return {
                "registered": True,
                "encrypted_cid": user_data['encrypted_cid'],
                "registered_at": user_data['timestamp']
            }
        else:
            return {
                "registered": False
            }


# Example usage
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    # Load credentials from environment
    master_key = os.getenv('MASTER_ENCRYPTION_KEY')
    pinata_api = os.getenv('PINATA_API_KEY')
    pinata_secret = os.getenv('PINATA_SECRET')
    
    if not all([master_key, pinata_api, pinata_secret]):
        print("❌ Please set environment variables in .env file:")
        print("   - MASTER_ENCRYPTION_KEY")
        print("   - PINATA_API_KEY")
        print("   - PINATA_SECRET")
        exit(1)
    
    # Initialize service
    service = RegistrationService(master_key, pinata_api, pinata_secret)
    
    # Example embeddings (mock data for testing)
    test_embeddings = {
        "face_embedding": [0.1] * 256,
        "voice_embedding": [0.2] * 80,
        "doc_face_embedding": [0.3] * 256
    }
    
    test_user = "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
    
    # Register user
    result = service.register_user(test_user, test_embeddings)
    
    if result['success']:
        print(f"\n📄 Blockchain Payload:")
        print(f"   DID: {result['blockchain_payload']['did']}")
        print(f"   Hash: {result['blockchain_payload']['identity_hash']}")
        print(f"\n🌐 IPFS URL: {result['ipfs_url']}")
    else:
        print(f"\n❌ Error: {result.get('error')}")

