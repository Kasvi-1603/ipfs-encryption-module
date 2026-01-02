"""
Example: How to Use Backend with ML Engine
Shows the proper flow for verification
"""

import os
import sys
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(__file__))

from backend.verification import VerificationService

# Load environment
load_dotenv()

# Initialize verification service
ver_service = VerificationService(
    os.getenv('MASTER_ENCRYPTION_KEY'),
    os.getenv('PINATA_API_KEY'),
    os.getenv('PINATA_SECRET')
)

# Test user
test_user = "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"

print("\n" + "="*70)
print("EXAMPLE: Retrieving Stored Embeddings for ML Engine")
print("="*70)

# Get stored embeddings (without comparison)
result = ver_service.get_stored_embeddings(test_user)

if result['success']:
    print(f"\n✅ Successfully retrieved embeddings!")
    print(f"\nRegistered at: {result['registered_at']}")
    print(f"User address: {result['user_address']}")
    
    stored_embeddings = result['embeddings']
    
    print(f"\n📊 Embeddings Retrieved:")
    print(f"   Face embedding: {len(stored_embeddings['face_embedding'])} dimensions")
    print(f"   Voice embedding: {len(stored_embeddings['voice_embedding'])} dimensions")
    print(f"   Doc embedding: {len(stored_embeddings['doc_face_embedding'])} dimensions")
    
    print(f"\n" + "="*70)
    print("NOW SEND THESE TO YOUR ML ENGINE FOR COMPARISON")
    print("="*70)
    
    # This is what you would do:
    print("\n# Pseudo-code for your integration:")
    print("""
    # 1. Get new embeddings from ML engine
    new_embeddings = ml_engine.generate_embeddings(new_face, new_voice, new_doc)
    
    # 2. Get stored embeddings from backend
    stored = ver_service.get_stored_embeddings(user_address)
    
    # 3. Send BOTH to ML engine for comparison
    comparison_result = ml_engine.compare_embeddings(
        stored_embeddings=stored['embeddings'],
        new_embeddings=new_embeddings
    )
    
    # 4. ML engine returns:
    # {
    #     "verified": True/False,
    #     "similarity_scores": {...},
    #     "confidence": 0.95
    # }
    
    # 5. Return result to frontend
    return comparison_result
    """)
    
else:
    print(f"\n❌ Error: {result.get('error')}")

print("\n" + "="*70)
print("✅ Backend provides decrypted embeddings")
print("✅ ML Engine does the comparison")
print("✅ Clear separation of concerns!")
print("="*70)

