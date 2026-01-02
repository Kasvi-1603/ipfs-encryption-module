"""
Verification Flow
Complete flow for verifying user biometric identity
"""

import os
import numpy as np
from datetime import datetime
from .encryption import BiometricEncryption
from .ipfs_client import IPFSClient
from .storage import UserStorage


class VerificationService:
    """
    Handles complete verification flow:
    1. Retrieve CID from storage
    2. Download from IPFS
    3. Decrypt embeddings
    4. Compare with new embeddings
    """
    
    def __init__(self, master_key, pinata_api_key, pinata_secret, storage_file="user_mappings.json"):
        """
        Initialize verification service
        
        Args:
            master_key (str): Master encryption key (64 hex characters)
            pinata_api_key (str): Pinata API key
            pinata_secret (str): Pinata secret key
            storage_file (str): Path to JSON storage file
        """
        self.encryptor = BiometricEncryption(master_key)
        self.ipfs_client = IPFSClient(pinata_api_key, pinata_secret)
        self.storage = UserStorage(storage_file)
        
        # Similarity thresholds (adjust based on your ML model)
        self.thresholds = {
            'face': 0.85,      # Face similarity threshold
            'voice': 0.80,     # Voice similarity threshold
            'document': 0.90,  # Document similarity threshold
            'overall': 0.85    # Overall threshold
        }
    
    def get_stored_embeddings(self, user_address):
        """
        Retrieve and decrypt stored embeddings (for ML engine comparison)
        
        Args:
            user_address (str): Ethereum address (0x...)
        
        Returns:
            dict: {
                "success": bool,
                "embeddings": {
                    "face_embedding": [256 floats],
                    "voice_embedding": [80 floats],
                    "doc_face_embedding": [256 floats]
                },
                "registered_at": str
            }
        """
        try:
            print(f"\n{'='*60}")
            print(f"📥 RETRIEVING STORED EMBEDDINGS")
            print(f"{'='*60}")
            print(f"User: {user_address}")
            
            # Step 1: Check if user is registered
            print(f"\n📋 Step 1: Checking registration...")
            if not self.storage.user_exists(user_address):
                return {
                    "success": False,
                    "error": "User not registered"
                }
            
            # Step 2: Retrieve CID and IV
            print(f"\n🔍 Step 2: Retrieving stored data...")
            user_data = self.storage.get_user_mapping(user_address)
            encrypted_cid = user_data['encrypted_cid']
            iv = user_data['iv']
            print(f"   CID: {encrypted_cid}")
            print(f"   Registered: {user_data['timestamp']}")
            
            # Step 3: Download from IPFS
            print(f"\n☁️  Step 3: Downloading from IPFS...")
            encrypted_data = self.ipfs_client.download_encrypted_data(encrypted_cid)
            
            # Step 4: Decrypt stored embeddings
            print(f"\n🔓 Step 4: Decrypting stored embeddings...")
            stored_embeddings = self.encryptor.decrypt_embeddings(encrypted_data, iv)
            print(f"   Decryption successful")
            
            print(f"\n{'='*60}")
            print(f"✅ EMBEDDINGS RETRIEVED")
            print(f"{'='*60}")
            
            # Return just the embeddings (no comparison)
            return {
                "success": True,
                "embeddings": {
                    "face_embedding": stored_embeddings['face_embedding'],
                    "voice_embedding": stored_embeddings['voice_embedding'],
                    "doc_face_embedding": stored_embeddings['doc_face_embedding']
                },
                "registered_at": stored_embeddings.get('timestamp'),
                "user_address": stored_embeddings.get('user_address')
            }
            
        except Exception as e:
            print(f"\n❌ Retrieval failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def verify_user(self, user_address, new_embeddings_dict, similarity_calculator=None):
        """
        Complete verification flow
        
        Args:
            user_address (str): Ethereum address (0x...)
            new_embeddings_dict (dict): New embeddings to verify
                {
                    "face_embedding": [256 floats],
                    "voice_embedding": [80 floats],
                    "doc_face_embedding": [256 floats]
                }
            similarity_calculator (callable): Optional custom similarity function
        
        Returns:
            dict: Verification result
                {
                    "success": bool,
                    "verified": bool,
                    "similarities": dict,
                    "overall_score": float
                }
        """
        try:
            print(f"\n{'='*60}")
            print(f"🔍 VERIFICATION STARTED")
            print(f"{'='*60}")
            print(f"User: {user_address}")
            
            # Step 1: Check if user is registered
            print(f"\n📋 Step 1: Checking registration...")
            if not self.storage.user_exists(user_address):
                return {
                    "success": False,
                    "error": "User not registered"
                }
            
            # Step 2: Retrieve CID and IV
            print(f"\n🔍 Step 2: Retrieving stored data...")
            user_data = self.storage.get_user_mapping(user_address)
            encrypted_cid = user_data['encrypted_cid']
            iv = user_data['iv']
            print(f"   CID: {encrypted_cid}")
            print(f"   Registered: {user_data['timestamp']}")
            
            # Step 3: Download from IPFS
            print(f"\n☁️  Step 3: Downloading from IPFS...")
            encrypted_data = self.ipfs_client.download_encrypted_data(encrypted_cid)
            
            # Step 4: Decrypt stored embeddings
            print(f"\n🔓 Step 4: Decrypting stored embeddings...")
            stored_embeddings = self.encryptor.decrypt_embeddings(encrypted_data, iv)
            print(f"   Decryption successful")
            print(f"   Original registration: {stored_embeddings.get('timestamp', 'N/A')}")
            
            # Step 5: Compare embeddings
            print(f"\n📊 Step 5: Comparing embeddings...")
            
            if similarity_calculator:
                # Use custom similarity function (from your ML model)
                similarities = similarity_calculator(new_embeddings_dict, stored_embeddings)
            else:
                # Use default cosine similarity
                similarities = self._calculate_similarities(new_embeddings_dict, stored_embeddings)
            
            print(f"   Face similarity: {similarities['face']:.4f} (threshold: {self.thresholds['face']})")
            print(f"   Voice similarity: {similarities['voice']:.4f} (threshold: {self.thresholds['voice']})")
            print(f"   Document similarity: {similarities['document']:.4f} (threshold: {self.thresholds['document']})")
            
            # Step 6: Calculate overall score and verify
            overall_score = self._calculate_overall_score(similarities)
            verified = overall_score >= self.thresholds['overall']
            
            print(f"\n{'='*60}")
            if verified:
                print(f"✅ VERIFICATION PASSED")
            else:
                print(f"❌ VERIFICATION FAILED")
            print(f"{'='*60}")
            print(f"Overall Score: {overall_score:.4f}")
            
            return {
                "success": True,
                "verified": verified,
                "similarities": similarities,
                "overall_score": overall_score,
                "thresholds": self.thresholds,
                "registered_at": stored_embeddings.get('timestamp')
            }
            
        except Exception as e:
            print(f"\n❌ Verification failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _calculate_similarities(self, new_embeddings, stored_embeddings):
        """
        Calculate cosine similarity between embeddings
        
        Args:
            new_embeddings (dict): New embeddings
            stored_embeddings (dict): Stored embeddings
        
        Returns:
            dict: Similarity scores for each modality
        """
        similarities = {}
        
        # Face similarity
        face_sim = self._cosine_similarity(
            new_embeddings['face_embedding'],
            stored_embeddings['face_embedding']
        )
        similarities['face'] = float(face_sim)
        
        # Voice similarity
        voice_sim = self._cosine_similarity(
            new_embeddings['voice_embedding'],
            stored_embeddings['voice_embedding']
        )
        similarities['voice'] = float(voice_sim)
        
        # Document similarity
        doc_sim = self._cosine_similarity(
            new_embeddings['doc_face_embedding'],
            stored_embeddings['doc_face_embedding']
        )
        similarities['document'] = float(doc_sim)
        
        return similarities
    
    def _cosine_similarity(self, vec1, vec2):
        """
        Calculate cosine similarity between two vectors
        
        Args:
            vec1 (list): First vector
            vec2 (list): Second vector
        
        Returns:
            float: Cosine similarity (0 to 1)
        """
        vec1 = np.array(vec1)
        vec2 = np.array(vec2)
        
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        similarity = dot_product / (norm1 * norm2)
        
        # Normalize to 0-1 range
        return (similarity + 1) / 2
    
    def _calculate_overall_score(self, similarities):
        """
        Calculate weighted overall score
        
        Args:
            similarities (dict): Individual similarity scores
        
        Returns:
            float: Overall weighted score
        """
        # Weighted average (adjust weights as needed)
        weights = {
            'face': 0.4,      # 40% weight for face
            'voice': 0.3,     # 30% weight for voice
            'document': 0.3   # 30% weight for document
        }
        
        overall = (
            similarities['face'] * weights['face'] +
            similarities['voice'] * weights['voice'] +
            similarities['document'] * weights['document']
        )
        
        return overall
    
    def set_thresholds(self, face=None, voice=None, document=None, overall=None):
        """
        Update similarity thresholds
        
        Args:
            face (float): Face similarity threshold (0-1)
            voice (float): Voice similarity threshold (0-1)
            document (float): Document similarity threshold (0-1)
            overall (float): Overall similarity threshold (0-1)
        """
        if face is not None:
            self.thresholds['face'] = face
        if voice is not None:
            self.thresholds['voice'] = voice
        if document is not None:
            self.thresholds['document'] = document
        if overall is not None:
            self.thresholds['overall'] = overall
        
        print(f"✅ Thresholds updated: {self.thresholds}")


# Example usage
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    # Load credentials from environment
    master_key = os.getenv('MASTER_ENCRYPTION_KEY')
    pinata_api = os.getenv('PINATA_API_KEY')
    pinata_secret = os.getenv('PINATA_SECRET')
    
    if not all([master_key, pinata_api, pinata_secret]):
        print("❌ Please set environment variables in .env file")
        exit(1)
    
    # Initialize service
    service = VerificationService(master_key, pinata_api, pinata_secret)
    
    # Example new embeddings (should be similar to stored ones for verification to pass)
    new_embeddings = {
        "face_embedding": [0.1] * 256,      # Mock data
        "voice_embedding": [0.2] * 80,
        "doc_face_embedding": [0.3] * 256
    }
    
    test_user = "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
    
    # Verify user
    result = service.verify_user(test_user, new_embeddings)
    
    if result['success']:
        if result['verified']:
            print(f"\n✅ User verified successfully!")
        else:
            print(f"\n❌ User verification failed!")
        
        print(f"\n📊 Detailed Scores:")
        print(f"   Face: {result['similarities']['face']:.4f}")
        print(f"   Voice: {result['similarities']['voice']:.4f}")
        print(f"   Document: {result['similarities']['document']:.4f}")
        print(f"   Overall: {result['overall_score']:.4f}")
    else:
        print(f"\n❌ Error: {result.get('error')}")

