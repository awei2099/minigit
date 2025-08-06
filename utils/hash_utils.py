#!/usr/bin/env python3
"""
Hash utilities for mini-git

This module provides SHA-1 hashing functionality that mimics Git's content-addressable storage.
In Git, every object (file content, tree, commit) is identified by its SHA-1 hash.
"""

import hashlib
import os
from typing import Union, Optional


def calculate_sha1(content: Union[str, bytes]) -> str:
    """
    Calculate SHA-1 hash of content.
    
    This is the core of Git's content-addressable storage system.
    The same content will always produce the same hash, making it perfect
    for detecting changes and storing objects efficiently.
    
    Args:
        content: String or bytes to hash
        
    Returns:
        SHA-1 hash as a 40-character hexadecimal string
    """
    if isinstance(content, str):
        content = content.encode('utf-8')
    
    # Create SHA-1 hash object
    sha1_hash = hashlib.sha1()
    sha1_hash.update(content)
    
    # Return hexadecimal representation
    return sha1_hash.hexdigest()


def hash_file(file_path: str) -> Optional[str]:
    """
    Calculate SHA-1 hash of a file's contents.
    
    This function reads a file and calculates its SHA-1 hash.
    In Git, this hash becomes the object ID for the file's content.
    
    Args:
        file_path: Path to the file to hash
        
    Returns:
        SHA-1 hash as a 40-character hexadecimal string, or None if file doesn't exist
    """
    try:
        with open(file_path, 'rb') as file:
            content = file.read()
            return calculate_sha1(content)
    except FileNotFoundError:
        return None
    except Exception as e:
        print(f"Error hashing file {file_path}: {e}")
        return None


def get_object_path(object_hash: str) -> str:
    """
    Generate the file path for a Git object based on its hash.
    
    Git stores objects in a directory structure based on the hash:
    - First 2 characters become the directory name
    - Remaining 38 characters become the filename
    
    This creates a balanced directory structure that prevents
    having too many files in a single directory.
    
    Args:
        object_hash: 40-character SHA-1 hash
        
    Returns:
        Path where the object should be stored
    """
    if len(object_hash) != 40:
        raise ValueError(f"Invalid hash length: {len(object_hash)}")
    
    # Split hash into directory (first 2 chars) and filename (remaining 38 chars)
    directory = object_hash[:2]
    filename = object_hash[2:]
    
    return f"objects/{directory}/{filename}"


def write_object(content: Union[str, bytes], object_type: str = "blob") -> str:
    """
    Write content to a Git object and return its hash.
    
    Git objects have a specific format:
    - Header: "type length\0"
    - Content: The actual data
    - The entire object is then compressed and stored
    
    Args:
        content: The content to store
        object_type: Type of object (blob, tree, commit)
        
    Returns:
        SHA-1 hash of the stored object
    """
    if isinstance(content, str):
        content = content.encode('utf-8')
    
    # Create Git object header: "type length\0"
    header = f"{object_type} {len(content)}\0".encode('utf-8')
    
    # Combine header and content
    full_content = header + content
    
    # Calculate hash of the full content
    object_hash = calculate_sha1(full_content)
    
    # Get the path where this object should be stored
    object_path = get_object_path(object_hash)
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(object_path), exist_ok=True)
    
    # Write the object to disk
    with open(object_path, 'wb') as f:
        f.write(full_content)
    
    return object_hash


def read_object(object_hash: str) -> tuple[bytes, str]:
    """
    Read a Git object from disk and return its content and type.
    
    Args:
        object_hash: SHA-1 hash of the object to read
        
    Returns:
        Tuple of (content, object_type)
    """
    object_path = get_object_path(object_hash)
    
    try:
        with open(object_path, 'rb') as f:
            data = f.read()
        
        # Find the null byte that separates header from content
        null_index = data.index(b'\0')
        
        # Parse header: "type length"
        header = data[:null_index].decode('utf-8')
        object_type, length_str = header.split(' ', 1)
        length = int(length_str)
        
        # Extract content (everything after the null byte)
        content = data[null_index + 1:null_index + 1 + length]
        
        return content, object_type
        
    except FileNotFoundError:
        raise ValueError(f"Object {object_hash} not found")
    except Exception as e:
        raise ValueError(f"Error reading object {object_hash}: {e}")


# Test the hash utilities
if __name__ == "__main__":
    # Test basic hashing
    test_content = "Hello, World!"
    hash_result = calculate_sha1(test_content)
    print(f"Hash of '{test_content}': {hash_result}")
    
    # Test object writing and reading
    test_hash = write_object(test_content, "blob")
    print(f"Stored object hash: {test_hash}")
    
    # Test object reading
    content, obj_type = read_object(test_hash)
    print(f"Read back: '{content.decode('utf-8')}' (type: {obj_type})")
