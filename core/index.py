#!/usr/bin/env python3
"""
Index (staging area) for mini-git

The index represents Git's staging area - the place where files are
prepared for the next commit. It tracks which files are staged and
their corresponding blob hashes.
"""

import os
import json
from typing import Dict, Set, Optional
from utils.hash_utils import calculate_sha1
from .blob import Blob


class Index:
    """
    Represents Git's staging area (index).
    
    The index tracks which files are staged for the next commit.
    It stores the mapping between file paths and their blob hashes.
    """
    
    def __init__(self, repo_path: str = "."):
        """
        Initialize the index.
        
        Args:
            repo_path: Path to the repository root
        """
        self.repo_path = repo_path
        self.index_path = os.path.join(repo_path, ".git", "index")
        self.staged_files: Dict[str, str] = {}  # path -> blob_hash
        self.load()
    
    def load(self) -> None:
        """
        Load the index from disk.
        
        The index is stored as a JSON file for simplicity.
        In real Git, it's a binary format.
        """
        if os.path.exists(self.index_path):
            try:
                with open(self.index_path, 'r') as f:
                    self.staged_files = json.load(f)
            except (json.JSONDecodeError, IOError):
                # If index is corrupted, start with empty staging area
                self.staged_files = {}
    
    def save(self) -> None:
        """
        Save the index to disk.
        """
        # Ensure .git directory exists
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
        
        with open(self.index_path, 'w') as f:
            json.dump(self.staged_files, f, indent=2)
    
    def add_file(self, file_path: str) -> bool:
        """
        Add a file to the staging area.
        
        Args:
            file_path: Path to the file to stage
            
        Returns:
            True if file was staged successfully, False otherwise
        """
        try:
            # Create blob from file
            blob = Blob.from_file(file_path)
            blob_hash = blob.save()
            
            # Add to staged files
            self.staged_files[file_path] = blob_hash
            
            # Save the updated index
            self.save()
            
            return True
            
        except FileNotFoundError:
            print(f"Error: File '{file_path}' not found")
            return False
        except Exception as e:
            print(f"Error staging file '{file_path}': {e}")
            return False
    
    def remove_file(self, file_path: str) -> bool:
        """
        Remove a file from the staging area.
        
        Args:
            file_path: Path to the file to unstage
            
        Returns:
            True if file was removed successfully, False otherwise
        """
        if file_path in self.staged_files:
            del self.staged_files[file_path]
            self.save()
            return True
        return False
    
    def get_staged_files(self) -> Dict[str, str]:
        """
        Get all staged files and their blob hashes.
        
        Returns:
            Dictionary mapping file paths to blob hashes
        """
        return self.staged_files.copy()
    
    def is_staged(self, file_path: str) -> bool:
        """
        Check if a file is staged.
        
        Args:
            file_path: Path to the file
            
        Returns:
            True if the file is staged, False otherwise
        """
        return file_path in self.staged_files
    
    def get_staged_hash(self, file_path: str) -> Optional[str]:
        """
        Get the blob hash of a staged file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Blob hash if file is staged, None otherwise
        """
        return self.staged_files.get(file_path)
    
    def clear(self) -> None:
        """
        Clear the staging area.
        """
        self.staged_files.clear()
        self.save()
    
    def get_staged_paths(self) -> Set[str]:
        """
        Get all staged file paths.
        
        Returns:
            Set of staged file paths
        """
        return set(self.staged_files.keys())
    
    def get_file_status(self, file_path: str) -> str:
        """
        Get the status of a file relative to the staging area.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Status string: 'staged', 'modified', 'untracked', or 'deleted'
        """
        if not os.path.exists(file_path):
            if file_path in self.staged_files:
                return 'deleted'
            return 'untracked'
        
        if file_path not in self.staged_files:
            return 'untracked'
        
        # Check if file has been modified since staging
        current_blob = Blob.from_file(file_path)
        staged_hash = self.staged_files[file_path]
        
        if current_blob.get_hash() == staged_hash:
            return 'staged'
        else:
            return 'modified'
    
    def get_all_statuses(self) -> Dict[str, str]:
        """
        Get status of all files in the working directory.
        
        Returns:
            Dictionary mapping file paths to their status
        """
        statuses = {}
        
        # Get all files in working directory
        for root, dirs, files in os.walk(self.repo_path):
            # Skip .git directory
            if '.git' in dirs:
                dirs.remove('.git')
            
            for file in files:
                file_path = os.path.join(root, file)
                relative_path = os.path.relpath(file_path, self.repo_path)
                statuses[relative_path] = self.get_file_status(relative_path)
        
        # Check for deleted files that were staged
        for staged_file in self.staged_files:
            if staged_file not in statuses:
                statuses[staged_file] = 'deleted'
        
        return statuses
    
    def create_tree_from_staged(self) -> str:
        """
        Create a tree object from all staged files.
        
        This method creates a tree object that represents the file
        structure of all staged files.
        
        Returns:
            SHA-1 hash of the created tree object
        """
        from .tree import Tree, TreeEntry
        
        # Group files by directory
        file_groups: Dict[str, Dict[str, str]] = {}
        
        for file_path, blob_hash in self.staged_files.items():
            directory = os.path.dirname(file_path) or "."
            filename = os.path.basename(file_path)
            
            if directory not in file_groups:
                file_groups[directory] = {}
            
            file_groups[directory][filename] = blob_hash
        
        # Create tree entries
        entries = []
        
        for file_path, blob_hash in self.staged_files.items():
            # Determine file mode
            full_path = os.path.join(self.repo_path, file_path)
            mode = "100644"  # Regular file
            if os.path.exists(full_path) and os.access(full_path, os.X_OK):
                mode = "100755"  # Executable file
            
            filename = os.path.basename(file_path)
            entry = TreeEntry(mode, filename, blob_hash)
            entries.append(entry)
        
        # Create and save tree
        tree = Tree(entries)
        return tree.save()


# Test the index functionality
if __name__ == "__main__":
    # Create a test index
    index = Index()
    
    # Test adding files (this would require actual files)
    print("Index created successfully")
    print(f"Staged files: {index.get_staged_files()}")
    
    # Test file status
    statuses = index.get_all_statuses()
    print(f"File statuses: {statuses}")
