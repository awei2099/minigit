#!/usr/bin/env python3
"""
Blob objects for mini-git

A blob represents the content of a file. In Git, blobs are the most basic
objects that store file data. They don't contain metadata like filename
or directory structure - that's handled by tree objects.
"""

from typing import Optional
from utils.hash_utils import calculate_sha1, write_object, read_object


class Blob:
    """
    Represents a file's content in the Git object database.
    
    A blob is the most basic Git object type. It stores the raw content
    of a file without any metadata. The filename and directory structure
    are stored in tree objects that reference blobs.
    """
    
    def __init__(self, content: str, hash_id: Optional[str] = None):
        """
        Initialize a blob object.
        
        Args:
            content: The file content as a string
            hash_id: Optional SHA-1 hash (calculated if not provided)
        """
        self.content = content
        self.hash_id = hash_id or calculate_sha1(content)
    
    @classmethod
    def from_file(cls, file_path: str) -> 'Blob':
        """
        Create a blob from a file on disk.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Blob object containing the file's content
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return cls(content)
        except FileNotFoundError:
            raise FileNotFoundError(f"File not found: {file_path}")
        except Exception as e:
            raise Exception(f"Error reading file {file_path}: {e}")
    
    @classmethod
    def from_hash(cls, hash_id: str) -> 'Blob':
        """
        Create a blob from a stored hash.
        
        This method reads a blob object from the Git object database
        using its SHA-1 hash.
        
        Args:
            hash_id: SHA-1 hash of the blob
            
        Returns:
            Blob object with content from the stored object
        """
        try:
            content, obj_type = read_object(hash_id)
            if obj_type != "blob":
                raise ValueError(f"Object {hash_id} is not a blob (type: {obj_type})")
            
            return cls(content.decode('utf-8'), hash_id)
        except Exception as e:
            raise ValueError(f"Error reading blob {hash_id}: {e}")
    
    def save(self) -> str:
        """
        Save the blob to the Git object database.
        
        This method writes the blob content to disk in Git's object format
        and returns the SHA-1 hash of the stored object.
        
        Returns:
            SHA-1 hash of the stored blob
        """
        self.hash_id = write_object(self.content, "blob")
        return self.hash_id
    
    def get_content(self) -> str:
        """
        Get the blob's content.
        
        Returns:
            The file content as a string
        """
        return self.content
    
    def get_hash(self) -> str:
        """
        Get the blob's SHA-1 hash.
        
        Returns:
            SHA-1 hash as a 40-character hexadecimal string
        """
        return self.hash_id
    
    def __str__(self) -> str:
        """
        String representation of the blob.
        
        Returns:
            String showing the blob's hash and content length
        """
        return f"Blob({self.hash_id[:8]}... - {len(self.content)} chars)"
    
    def __eq__(self, other) -> bool:
        """
        Check if two blobs are equal (same content).
        
        Args:
            other: Another blob object
            
        Returns:
            True if blobs have the same content, False otherwise
        """
        if not isinstance(other, Blob):
            return False
        return self.content == other.content
    
    def __hash__(self) -> int:
        """
        Hash of the blob (based on its content).
        
        Returns:
            Hash value for the blob
        """
        return hash(self.content)


# Test the blob functionality
if __name__ == "__main__":
    # Test creating a blob from content
    test_content = "Hello, World!\nThis is a test file."
    blob = Blob(test_content)
    print(f"Created blob: {blob}")
    print(f"Hash: {blob.get_hash()}")
    
    # Test saving and loading
    saved_hash = blob.save()
    print(f"Saved blob with hash: {saved_hash}")
    
    # Test loading from hash
    loaded_blob = Blob.from_hash(saved_hash)
    print(f"Loaded blob: {loaded_blob}")
    print(f"Content matches: {blob.get_content() == loaded_blob.get_content()}")
