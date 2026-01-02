"""
AES-256-CBC Encryption Module
Handles encryption and decryption of biometric embeddings
"""

import os
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
import json


class BiometricEncryption:
    """
    Encrypts and decrypts biometric embeddings using AES-256-CBC
    """
    
    def __init__(self, master_key_hex):
        """
        Initialize with master key from environment
        
        Args:
            master_key_hex (str): 64-character hex string (32 bytes)
        """
        self.algorithm = 'AES-256-CBC'
        self.key_size = 32  # 256 bits
        self.block_size = 16  # 128 bits (AES block size)
        
        # Convert hex string to bytes
        self.master_key = bytes.fromhex(master_key_hex)
        
        if len(self.master_key) != self.key_size:
            raise ValueError(f"Master key must be {self.key_size} bytes (64 hex characters)")
    
    def encrypt_embeddings(self, embeddings_dict):
        """
        Encrypt biometric embeddings dictionary
        
        Args:
            embeddings_dict (dict): Dictionary containing face, voice, doc embeddings
            Example: {
                "face_embedding": [256 floats],
                "voice_embedding": [80 floats],
                "doc_face_embedding": [256 floats],
                "user_address": "0x...",
                "timestamp": "2026-01-02T..."
            }
        
        Returns:
            tuple: (encrypted_data: bytes, iv_hex: str)
        """
        # Convert embeddings to JSON string
        json_str = json.dumps(embeddings_dict)
        data_bytes = json_str.encode('utf-8')
        
        # Generate random IV (Initialization Vector) - unique for each encryption
        iv = get_random_bytes(self.block_size)
        
        # Create cipher
        cipher = AES.new(self.master_key, AES.MODE_CBC, iv)
        
        # Pad data to multiple of block size (PKCS7 padding)
        padded_data = pad(data_bytes, self.block_size)
        
        # Encrypt
        encrypted_data = cipher.encrypt(padded_data)
        
        # Return encrypted data and IV (IV needed for decryption)
        return encrypted_data, iv.hex()
    
    def decrypt_embeddings(self, encrypted_data, iv_hex):
        """
        Decrypt biometric embeddings
        
        Args:
            encrypted_data (bytes): Encrypted data from IPFS
            iv_hex (str): Initialization vector as hex string
        
        Returns:
            dict: Original embeddings dictionary
        """
        # Convert IV from hex to bytes
        iv = bytes.fromhex(iv_hex)
        
        # Create decipher
        decipher = AES.new(self.master_key, AES.MODE_CBC, iv)
        
        # Decrypt
        decrypted_padded = decipher.decrypt(encrypted_data)
        
        # Remove padding
        decrypted_data = unpad(decrypted_padded, self.block_size)
        
        # Convert back to JSON
        json_str = decrypted_data.decode('utf-8')
        embeddings_dict = json.loads(json_str)
        
        return embeddings_dict
    
    @staticmethod
    def generate_master_key():
        """
        Generate a new random master key (for initial setup)
        
        Returns:
            str: 64-character hex string (32 bytes)
        """
        key = get_random_bytes(32)
        return key.hex()
    
    def calculate_encrypted_size(self, embeddings_dict):
        """
        Calculate expected encrypted size
        
        Args:
            embeddings_dict (dict): Embeddings dictionary
        
        Returns:
            dict: Size information
        """
        json_str = json.dumps(embeddings_dict)
        original_size = len(json_str.encode('utf-8'))
        
        # Calculate padded size (next multiple of 16)
        padded_size = ((original_size // self.block_size) + 1) * self.block_size
        blocks_needed = padded_size // self.block_size
        
        return {
            'original_size': original_size,
            'padded_size': padded_size,
            'blocks_needed': blocks_needed,
            'padding_added': padded_size - original_size
        }


# Example usage
if __name__ == "__main__":
    # Generate a master key (do this once during setup)
    print("Generating master key...")
    master_key = BiometricEncryption.generate_master_key()
    print(f"Master Key (save to .env): {master_key}")
    print(f"Length: {len(master_key)} characters (32 bytes)")
    
    # Example embeddings (592 dimensions = 2368 bytes for floats)
    test_embeddings = {
        "face_embedding": [0.1] * 256,
        "voice_embedding": [0.2] * 80,
        "doc_face_embedding": [0.3] * 256,
        "user_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
        "timestamp": "2026-01-02T10:30:00Z"
    }
    
    # Encrypt
    encryptor = BiometricEncryption(master_key)
    size_info = encryptor.calculate_encrypted_size(test_embeddings)
    print(f"\nSize Info:")
    print(f"  Original: {size_info['original_size']} bytes")
    print(f"  Padded: {size_info['padded_size']} bytes")
    print(f"  Blocks: {size_info['blocks_needed']}")
    
    encrypted_data, iv = encryptor.encrypt_embeddings(test_embeddings)
    print(f"\nEncryption:")
    print(f"  Encrypted size: {len(encrypted_data)} bytes")
    print(f"  IV: {iv}")
    
    # Decrypt
    decrypted = encryptor.decrypt_embeddings(encrypted_data, iv)
    print(f"\nDecryption successful: {decrypted['user_address']}")

