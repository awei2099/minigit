#!/usr/bin/env python3
"""
Tree objects for mini-git

A tree represents a directory structure in Git. It contains references to
other trees (subdirectories) and blobs (files). Trees are how Git
organizes the file system structure.
"""

import os
from typing import Dict, List, Optional, Tuple
from utils.hash_utils import calculate_sha1, write_object, read_object
from .blob import Blob


class TreeEntry:
    """
    Represents a single entry in a tree object.
    
    Each entry contains:
    - mode: File permissions (e.g., "100644" for regular file)
    - name: Filename or directory name
    - hash: SHA-1 hash of the referenced object (blob or tree)
    """
    
    def __init__(self, mode: str, name: str, hash_id: str):
        """
        Initialize a tree entry.
        
        Args:
            mode: File mode/permissions
            name: Name of the file or directory
            hash_id: SHA-1 hash of the referenced object
        """
        self.mode = mode
        self.name = name
        self.hash_id = hash_id
    
    def to_bytes(self) -> bytes:
        """
        Convert the tree entry to bytes for storage.
        
        Git tree entries are stored in the format:
        "mode name\0hash"
        
        Returns:
            Bytes representation of the tree entry
        """
        # Format: "mode name\0hash"
        entry_str = f"{self.mode} {self.name}\0"
        entry_bytes = entry_str.encode('utf-8')
        
        # Convert hash from hex string to bytes
        hash_bytes = bytes.fromhex(self.hash_id)
        
        return entry_bytes + hash_bytes
    
    @classmethod
    def from_bytes(cls, data: bytes, start_pos: int) -> Tuple['TreeEntry', int]:
        """
        Create a tree entry from bytes.
        
        Args:
            data: Raw bytes data
            start_pos: Starting position in the data
            
        Returns:
            Tuple of (TreeEntry, new_position)
        """
        # Find the null byte that separates name from hash
        null_pos = data.index(b'\0', start_pos)
        
        # Parse the header: "mode name"
        header = data[start_pos:null_pos].decode('utf-8')
        mode, name = header.split(' ', 1)
        
        # Extract the hash (20 bytes after the null byte)
        hash_start = null_pos + 1
        hash_end = hash_start + 20
        hash_bytes = data[hash_start:hash_end]
        hash_id = hash_bytes.hex()
        
        # Calculate new position for next entry
        new_pos = hash_end
        
        return cls(mode, name, hash_id), new_pos
    
    def __str__(self) -> str:
        """
        String representation of the tree entry.
        
        Returns:
            String showing mode, name, and hash
        """
        return f"{self.mode} {self.name} {self.hash_id}"


class Tree:
    """
    Represents a directory structure in Git.
    
    A tree contains multiple TreeEntry objects, each representing a file
    or subdirectory. Trees are how Git organizes the file system structure.
    """
    
    def __init__(self, entries: Optional[List[TreeEntry]] = None, hash_id: Optional[str] = None):
        """
        Initialize a tree object.
        
        Args:
            entries: List of tree entries
            hash_id: Optional SHA-1 hash (calculated if not provided)
        """
        self.entries = entries or []
        self.hash_id = hash_id
    
    @classmethod
    def from_directory(cls, directory_path: str, base_path: str = ".") -> 'Tree':
        """
        Create a tree from a directory on disk.
        
        This method recursively reads a directory and creates a tree
        representing its structure.
        
        Args:
            directory_path: Path to the directory
            base_path: Base path for relative paths
            
        Returns:
            Tree object representing the directory structure
        """
        entries = []
        
        try:
            # Get all files and directories in the directory
            items = os.listdir(directory_path)
            
            for item in sorted(items):
                item_path = os.path.join(directory_path, item)
                relative_path = os.path.relpath(item_path, base_path)
                
                if os.path.isfile(item_path):
                    # Create blob for file
                    blob = Blob.from_file(item_path)
                    blob_hash = blob.save()
                    
                    # Determine file mode
                    mode = "100644"  # Regular file
                    if os.access(item_path, os.X_OK):
                        mode = "100755"  # Executable file
                    
                    entry = TreeEntry(mode, item, blob_hash)
                    entries.append(entry)
                
                elif os.path.isdir(item_path):
                    # Recursively create tree for subdirectory
                    subtree = Tree.from_directory(item_path, base_path)
                    subtree_hash = subtree.save()
                    
                    entry = TreeEntry("040000", item, subtree_hash)  # Directory
                    entries.append(entry)
        
        except PermissionError:
            # Skip directories we can't read
            pass
        
        return cls(entries)
    
    @classmethod
    def from_hash(cls, hash_id: str) -> 'Tree':
        """
        Create a tree from a stored hash.
        
        Args:
            hash_id: SHA-1 hash of the tree
            
        Returns:
            Tree object with entries from the stored object
        """
        try:
            content, obj_type = read_object(hash_id)
            if obj_type != "tree":
                raise ValueError(f"Object {hash_id} is not a tree (type: {obj_type})")
            
            # Parse tree entries from content
            entries = []
            pos = 0
            
            while pos < len(content):
                entry, pos = TreeEntry.from_bytes(content, pos)
                entries.append(entry)
            
            return cls(entries, hash_id)
        except Exception as e:
            raise ValueError(f"Error reading tree {hash_id}: {e}")
    
    def save(self) -> str:
        """
        Save the tree to the Git object database.
        
        Returns:
            SHA-1 hash of the stored tree
        """
        # Convert all entries to bytes
        content = b''
        for entry in self.entries:
            content += entry.to_bytes()
        
        # Write the tree object
        self.hash_id = write_object(content, "tree")
        return self.hash_id
    
    def get_entries(self) -> List[TreeEntry]:
        """
        Get all entries in the tree.
        
        Returns:
            List of tree entries
        """
        return self.entries
    
    def get_hash(self) -> str:
        """
        Get the tree's SHA-1 hash.
        
        Returns:
            SHA-1 hash as a 40-character hexadecimal string
        """
        return self.hash_id
    
    def find_entry(self, name: str) -> Optional[TreeEntry]:
        """
        Find a specific entry by name.
        
        Args:
            name: Name of the entry to find
            
        Returns:
            TreeEntry if found, None otherwise
        """
        for entry in self.entries:
            if entry.name == name:
                return entry
        return None
    
    def __str__(self) -> str:
        """
        String representation of the tree.
        
        Returns:
            String showing the tree's hash and number of entries
        """
        return f"Tree({self.hash_id[:8] if self.hash_id else 'None'}... - {len(self.entries)} entries)"
    
    def __len__(self) -> int:
        """
        Get the number of entries in the tree.
        
        Returns:
            Number of entries
        """
        return len(self.entries)


# Test the tree functionality
if __name__ == "__main__":
    # Create a simple test tree
    entries = [
        TreeEntry("100644", "file1.txt", "a" * 40),
        TreeEntry("100755", "script.sh", "b" * 40),
        TreeEntry("040000", "subdir", "c" * 40)
    ]
    
    tree = Tree(entries)
    print(f"Created tree: {tree}")
    
    # Test saving and loading
    saved_hash = tree.save()
    print(f"Saved tree with hash: {saved_hash}")
    
    # Test loading from hash
    loaded_tree = Tree.from_hash(saved_hash)
    print(f"Loaded tree: {loaded_tree}")
    print(f"Entries match: {len(tree.entries) == len(loaded_tree.entries)}")
