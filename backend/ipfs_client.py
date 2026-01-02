"""
IPFS Client Module
Handles upload and download of encrypted data via Pinata
"""

import requests
from io import BytesIO


class IPFSClient:
    """
    Client for interacting with IPFS via Pinata service
    """
    
    def __init__(self, api_key, secret_key):
        """
        Initialize Pinata client
        
        Args:
            api_key (str): Pinata API key
            secret_key (str): Pinata secret API key
        """
        self.api_key = api_key
        self.secret_key = secret_key
        self.pin_url = "https://api.pinata.cloud/pinning/pinFileToIPFS"
        self.gateway_url = "https://gateway.pinata.cloud/ipfs/"
    
    def upload_encrypted_data(self, encrypted_data, filename="biometric_data.enc"):
        """
        Upload encrypted biometric data to IPFS via Pinata
        
        Args:
            encrypted_data (bytes): Encrypted embeddings
            filename (str): Optional filename for the upload
        
        Returns:
            str: IPFS CID (Content Identifier)
        
        Raises:
            Exception: If upload fails
        """
        try:
            # Prepare file for upload
            files = {
                'file': (filename, BytesIO(encrypted_data), 'application/octet-stream')
            }
            
            # Headers for Pinata authentication
            headers = {
                'pinata_api_key': self.api_key,
                'pinata_secret_api_key': self.secret_key
            }
            
            # Upload to IPFS
            response = requests.post(
                self.pin_url,
                files=files,
                headers=headers,
                timeout=60  # 60 second timeout
            )
            
            response.raise_for_status()
            
            # Extract CID from response
            result = response.json()
            cid = result['IpfsHash']
            
            print(f"✅ Uploaded to IPFS: {cid}")
            print(f"   Size: {result.get('PinSize', 'N/A')} bytes")
            
            return cid
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"IPFS upload failed: {str(e)}")
    
    def download_encrypted_data(self, cid):
        """
        Download encrypted data from IPFS
        
        Args:
            cid (str): IPFS Content Identifier
        
        Returns:
            bytes: Encrypted data
        
        Raises:
            Exception: If download fails
        """
        try:
            url = f"{self.gateway_url}{cid}"
            
            print(f"📥 Downloading from IPFS: {cid}")
            
            response = requests.get(url, timeout=60)
            response.raise_for_status()
            
            encrypted_data = response.content
            
            print(f"✅ Downloaded {len(encrypted_data)} bytes")
            
            return encrypted_data
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"IPFS download failed: {str(e)}")
    
    def get_ipfs_url(self, cid):
        """
        Get public IPFS gateway URL for a CID
        
        Args:
            cid (str): IPFS Content Identifier
        
        Returns:
            str: Public gateway URL
        """
        return f"{self.gateway_url}{cid}"
    
    def test_connection(self):
        """
        Test Pinata API connection
        
        Returns:
            bool: True if connection successful
        """
        try:
            test_url = "https://api.pinata.cloud/data/testAuthentication"
            headers = {
                'pinata_api_key': self.api_key,
                'pinata_secret_api_key': self.secret_key
            }
            
            response = requests.get(test_url, headers=headers, timeout=10)
            response.raise_for_status()
            
            result = response.json()
            print(f"✅ Pinata connection successful")
            print(f"   Message: {result.get('message', 'N/A')}")
            return True
            
        except Exception as e:
            print(f"❌ Pinata connection failed: {str(e)}")
            return False


# Example usage
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    # Load environment variables
    load_dotenv()
    
    api_key = os.getenv('PINATA_API_KEY')
    secret_key = os.getenv('PINATA_SECRET')
    
    if not api_key or not secret_key:
        print("⚠️  Please set PINATA_API_KEY and PINATA_SECRET in .env file")
        exit(1)
    
    # Initialize client
    client = IPFSClient(api_key, secret_key)
    
    # Test connection
    print("Testing Pinata connection...")
    client.test_connection()
    
    # Test upload (example)
    test_data = b"This is encrypted biometric data (example)"
    print(f"\nUploading test data ({len(test_data)} bytes)...")
    
    try:
        cid = client.upload_encrypted_data(test_data, "test_data.enc")
        print(f"\nPublic URL: {client.get_ipfs_url(cid)}")
        
        # Test download
        print(f"\nDownloading data...")
        downloaded = client.download_encrypted_data(cid)
        
        if downloaded == test_data:
            print("✅ Upload/Download test successful!")
        else:
            print("❌ Data mismatch!")
            
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")

