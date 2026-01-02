"""
Storage Module
Manages user CID mappings in JSON file
"""

import json
import os
from datetime import datetime
from filelock import FileLock


class UserStorage:
    """
    Manages storage of user address -> CID mappings in JSON file
    """
    
    def __init__(self, storage_file="user_mappings.json"):
        """
        Initialize storage
        
        Args:
            storage_file (str): Path to JSON file for storing mappings
        """
        self.storage_file = storage_file
        self.lock_file = f"{storage_file}.lock"
        
        # Initialize file if doesn't exist
        if not os.path.exists(self.storage_file):
            self._initialize_storage()
    
    def _initialize_storage(self):
        """Create empty storage file"""
        with open(self.storage_file, 'w') as f:
            json.dump({}, f, indent=2)
        print(f"✅ Initialized storage file: {self.storage_file}")
    
    def store_user_mapping(self, user_address, encrypted_cid, iv):
        """
        Store CID and IV mapping for a user
        
        Args:
            user_address (str): Ethereum address (0x...)
            encrypted_cid (str): IPFS CID of encrypted embeddings
            iv (str): Initialization vector (hex string)
        
        Returns:
            bool: True if successful
        """
        # Use file locking to prevent concurrent write issues
        lock = FileLock(self.lock_file, timeout=10)
        
        try:
            with lock:
                # Read current mappings
                with open(self.storage_file, 'r') as f:
                    mappings = json.load(f)
                
                # Add/update user mapping
                mappings[user_address] = {
                    'encrypted_cid': encrypted_cid,
                    'iv': iv,
                    'timestamp': datetime.now().isoformat(),
                    'updated_at': datetime.now().isoformat()
                }
                
                # Write back to file
                with open(self.storage_file, 'w') as f:
                    json.dump(mappings, f, indent=2)
                
                print(f"✅ Stored mapping for user: {user_address[:10]}...")
                return True
                
        except Exception as e:
            print(f"❌ Failed to store mapping: {str(e)}")
            return False
    
    def get_user_mapping(self, user_address):
        """
        Retrieve CID and IV for a user
        
        Args:
            user_address (str): Ethereum address
        
        Returns:
            dict: {'encrypted_cid': str, 'iv': str, 'timestamp': str} or None
        """
        try:
            with open(self.storage_file, 'r') as f:
                mappings = json.load(f)
            
            user_data = mappings.get(user_address)
            
            if user_data:
                print(f"✅ Found mapping for user: {user_address[:10]}...")
                return user_data
            else:
                print(f"❌ No mapping found for user: {user_address[:10]}...")
                return None
                
        except Exception as e:
            print(f"❌ Failed to retrieve mapping: {str(e)}")
            return None
    
    def user_exists(self, user_address):
        """
        Check if user has registered
        
        Args:
            user_address (str): Ethereum address
        
        Returns:
            bool: True if user exists
        """
        try:
            with open(self.storage_file, 'r') as f:
                mappings = json.load(f)
            return user_address in mappings
        except:
            return False
    
    def get_all_users(self):
        """
        Get list of all registered user addresses
        
        Returns:
            list: List of user addresses
        """
        try:
            with open(self.storage_file, 'r') as f:
                mappings = json.load(f)
            return list(mappings.keys())
        except:
            return []
    
    def get_user_count(self):
        """
        Get total number of registered users
        
        Returns:
            int: Number of users
        """
        return len(self.get_all_users())
    
    def delete_user_mapping(self, user_address):
        """
        Delete user mapping (use with caution!)
        
        Args:
            user_address (str): Ethereum address
        
        Returns:
            bool: True if successful
        """
        lock = FileLock(self.lock_file, timeout=10)
        
        try:
            with lock:
                with open(self.storage_file, 'r') as f:
                    mappings = json.load(f)
                
                if user_address in mappings:
                    del mappings[user_address]
                    
                    with open(self.storage_file, 'w') as f:
                        json.dump(mappings, f, indent=2)
                    
                    print(f"✅ Deleted mapping for user: {user_address[:10]}...")
                    return True
                else:
                    print(f"⚠️  User not found: {user_address[:10]}...")
                    return False
                    
        except Exception as e:
            print(f"❌ Failed to delete mapping: {str(e)}")
            return False
    
    def backup_storage(self, backup_file=None):
        """
        Create backup of storage file
        
        Args:
            backup_file (str): Optional backup filename
        
        Returns:
            str: Backup filename
        """
        if not backup_file:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_file = f"{self.storage_file}.backup_{timestamp}"
        
        try:
            import shutil
            shutil.copy2(self.storage_file, backup_file)
            print(f"✅ Backup created: {backup_file}")
            return backup_file
        except Exception as e:
            print(f"❌ Backup failed: {str(e)}")
            return None


# Example usage
if __name__ == "__main__":
    # Initialize storage
    storage = UserStorage("user_mappings.json")
    
    # Test user data
    test_user = "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
    test_cid = "QmXoypizjW3WknFiJnKLwHCnL72vedxjQkDDP1mXWo6uco"
    test_iv = "a1b2c3d4e5f6789012345678abcdef12"
    
    # Store mapping
    print("\n1. Storing user mapping...")
    storage.store_user_mapping(test_user, test_cid, test_iv)
    
    # Retrieve mapping
    print("\n2. Retrieving user mapping...")
    user_data = storage.get_user_mapping(test_user)
    if user_data:
        print(f"   CID: {user_data['encrypted_cid']}")
        print(f"   IV: {user_data['iv']}")
        print(f"   Timestamp: {user_data['timestamp']}")
    
    # Check if user exists
    print("\n3. Checking if user exists...")
    exists = storage.user_exists(test_user)
    print(f"   User exists: {exists}")
    
    # Get user count
    print("\n4. Getting user count...")
    count = storage.get_user_count()
    print(f"   Total users: {count}")
    
    # Create backup
    print("\n5. Creating backup...")
    storage.backup_storage()

