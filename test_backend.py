"""
Example Test Script
Demonstrates complete registration and verification flow
"""

import os
import sys
from dotenv import load_dotenv

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from backend.registration import RegistrationService
from backend.verification import VerificationService
from backend.encryption import BiometricEncryption


def setup_environment():
    """Load and validate environment variables"""
    load_dotenv()
    
    master_key = os.getenv('MASTER_ENCRYPTION_KEY')
    pinata_api = os.getenv('PINATA_API_KEY')
    pinata_secret = os.getenv('PINATA_SECRET')
    
    if not master_key:
        print("\n⚠️  No MASTER_ENCRYPTION_KEY found. Generating new key...")
        master_key = BiometricEncryption.generate_master_key()
        print(f"Generated Master Key: {master_key}")
        print("\n📝 Please add this to your .env file:")
        print(f"MASTER_ENCRYPTION_KEY={master_key}\n")
        
        # Save to .env file
        with open('.env', 'a') as f:
            f.write(f"\nMASTER_ENCRYPTION_KEY={master_key}\n")
        print("✅ Saved to .env file")
    
    if not pinata_api or not pinata_secret:
        print("\n❌ Missing Pinata credentials!")
        print("Please set in .env file:")
        print("  PINATA_API_KEY=your_key")
        print("  PINATA_SECRET=your_secret")
        print("\nGet keys from: https://app.pinata.cloud/keys")
        return None
    
    return {
        'master_key': master_key,
        'pinata_api': pinata_api,
        'pinata_secret': pinata_secret
    }


def test_registration(credentials):
    """Test registration flow"""
    print("\n" + "="*70)
    print("TEST 1: REGISTRATION")
    print("="*70)
    
    # Initialize service
    service = RegistrationService(
        credentials['master_key'],
        credentials['pinata_api'],
        credentials['pinata_secret']
    )
    
    # Mock embeddings (replace with your ML model output)
    test_embeddings = {
        "face_embedding": [0.123 + i*0.001 for i in range(256)],
        "voice_embedding": [0.456 + i*0.001 for i in range(80)],
        "doc_face_embedding": [0.789 + i*0.001 for i in range(256)]
    }
    
    test_user = "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
    
    # Register
    result = service.register_user(test_user, test_embeddings)
    
    if result['success']:
        print("\n✅ Registration Test PASSED")
        print(f"\n📄 Blockchain Payload:")
        print(f"   DID: {result['blockchain_payload']['did']}")
        print(f"   Identity Hash: {result['blockchain_payload']['identity_hash']}")
        print(f"\n🌐 IPFS URL: {result['ipfs_url']}")
        return True
    else:
        print(f"\n❌ Registration Test FAILED: {result.get('error')}")
        return False


def test_verification(credentials):
    """Test retrieval of stored embeddings (no comparison - that's ML engine's job)"""
    print("\n" + "="*70)
    print("TEST 2: RETRIEVAL (Get Stored Embeddings)")
    print("="*70)
    
    # Initialize service
    service = VerificationService(
        credentials['master_key'],
        credentials['pinata_api'],
        credentials['pinata_secret']
    )
    
    test_user = "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
    
    # Get stored embeddings (without comparison)
    result = service.get_stored_embeddings(test_user)
    
    if result['success']:
        embeddings = result['embeddings']
        
        print("\n✅ Retrieval Test PASSED")
        print(f"\n📊 Retrieved Embeddings:")
        print(f"   Face embedding: {len(embeddings['face_embedding'])} dimensions")
        print(f"   Voice embedding: {len(embeddings['voice_embedding'])} dimensions")
        print(f"   Doc embedding: {len(embeddings['doc_face_embedding'])} dimensions")
        print(f"\n   Registered at: {result['registered_at']}")
        print(f"\n💡 These embeddings can now be sent to ML engine for comparison")
        return True
    else:
        print(f"\n❌ Retrieval Test FAILED: {result.get('error')}")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("🧪 BACKEND SYSTEM TEST")
    print("="*70)
    
    # Setup
    credentials = setup_environment()
    if not credentials:
        return
    
    # Test registration
    reg_success = test_registration(credentials)
    
    if not reg_success:
        print("\n❌ Skipping verification test (registration failed)")
        return
    
    # Test verification
    ver_success = test_verification(credentials)
    
    # Summary
    print("\n" + "="*70)
    print("📋 TEST SUMMARY")
    print("="*70)
    print(f"Registration: {'✅ PASSED' if reg_success else '❌ FAILED'}")
    print(f"Retrieval: {'✅ PASSED' if ver_success else '❌ FAILED'}")
    print("="*70)
    
    if reg_success and ver_success:
        print("\n🎉 All tests passed! Backend is ready.")
        print("\n📝 Next steps:")
        print("   1. Integrate with your ML model (multimodal.py)")
        print("   2. Backend retrieves embeddings → ML engine compares")
        print("   3. Add Flask routes for registration/verification")
        print("   4. Connect to blockchain contract")
        print("\n💡 Backend handles: Encryption, IPFS, Storage")
        print("💡 ML Engine handles: Comparison, Similarity scores")
    else:
        print("\n⚠️  Some tests failed. Check errors above.")


if __name__ == "__main__":
    main()

