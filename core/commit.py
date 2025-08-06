#!/usr/bin/env python3
"""
Commit objects for mini-git

A commit represents a snapshot of the repository at a specific point in time.
It contains metadata about the commit (author, message, timestamp) and
references to the tree object that represents the file structure.
"""

import time
from typing import Optional, List
from utils.hash_utils import calculate_sha1, write_object, read_object


class Commit:
    """
    Represents a commit in the Git repository.
    
    A commit contains:
    - tree_hash: SHA-1 hash of the tree object (file structure)
    - parent_hashes: List of parent commit hashes
    - author: Author name and email
    - committer: Committer name and email
    - message: Commit message
    - timestamp: Unix timestamp of the commit
    """
    
    def __init__(self, tree_hash: str, message: str, author: str = "Unknown <unknown@example.com>",
                 parent_hashes: Optional[List[str]] = None, hash_id: Optional[str] = None):
        """
        Initialize a commit object.
        
        Args:
            tree_hash: SHA-1 hash of the tree object
            message: Commit message
            author: Author information (name <email>)
            parent_hashes: List of parent commit hashes
            hash_id: Optional SHA-1 hash (calculated if not provided)
        """
        self.tree_hash = tree_hash
        self.message = message
        self.author = author
        self.committer = author  # For simplicity, use same as author
        self.timestamp = int(time.time())
        self.parent_hashes = parent_hashes or []
        self.hash_id = hash_id
    
    @classmethod
    def from_hash(cls, hash_id: str) -> 'Commit':
        """
        Create a commit from a stored hash.
        
        Args:
            hash_id: SHA-1 hash of the commit
            
        Returns:
            Commit object with data from the stored object
        """
        try:
            content, obj_type = read_object(hash_id)
            if obj_type != "commit":
                raise ValueError(f"Object {hash_id} is not a commit (type: {obj_type})")
            
            # Parse commit content
            lines = content.decode('utf-8').split('\n')
            
            tree_hash = None
            parent_hashes = []
            author = "Unknown <unknown@example.com>"
            committer = "Unknown <unknown@example.com>"
            message_lines = []
            
            in_message = False
            
            for line in lines:
                if in_message:
                    message_lines.append(line)
                elif line.startswith('tree '):
                    tree_hash = line[5:]  # Remove 'tree ' prefix
                elif line.startswith('parent '):
                    parent_hashes.append(line[7:])  # Remove 'parent ' prefix
                elif line.startswith('author '):
                    author = line[7:]  # Remove 'author ' prefix
                elif line.startswith('committer '):
                    committer = line[10:]  # Remove 'committer ' prefix
                elif line == '':
                    in_message = True
                elif line.startswith('encoding '):
                    # Skip encoding line
                    pass
            
            message = '\n'.join(message_lines)
            
            commit = cls(tree_hash, message, author, parent_hashes, hash_id)
            commit.committer = committer
            
            # Parse timestamp from author/committer line
            # Format: "name <email> timestamp timezone"
            try:
                author_parts = author.split(' ')
                if len(author_parts) >= 3:
                    commit.timestamp = int(author_parts[-2])
            except (ValueError, IndexError):
                pass
            
            return commit
            
        except Exception as e:
            raise ValueError(f"Error reading commit {hash_id}: {e}")
    
    def save(self) -> str:
        """
        Save the commit to the Git object database.
        
        Returns:
            SHA-1 hash of the stored commit
        """
        # Build commit content in Git format
        lines = []
        
        # Tree reference
        lines.append(f"tree {self.tree_hash}")
        
        # Parent references
        for parent_hash in self.parent_hashes:
            lines.append(f"parent {parent_hash}")
        
        # Author and committer
        lines.append(f"author {self.author} {self.timestamp} +0000")
        lines.append(f"committer {self.committer} {self.timestamp} +0000")
        
        # Empty line separates headers from message
        lines.append("")
        
        # Commit message
        lines.append(self.message)
        
        # Join all lines
        content = '\n'.join(lines)
        
        # Write the commit object
        self.hash_id = write_object(content, "commit")
        return self.hash_id
    
    def get_hash(self) -> str:
        """
        Get the commit's SHA-1 hash.
        
        Returns:
            SHA-1 hash as a 40-character hexadecimal string
        """
        return self.hash_id
    
    def get_tree_hash(self) -> str:
        """
        Get the tree hash referenced by this commit.
        
        Returns:
            SHA-1 hash of the tree object
        """
        return self.tree_hash
    
    def get_parent_hashes(self) -> List[str]:
        """
        Get the parent commit hashes.
        
        Returns:
            List of parent commit hashes
        """
        return self.parent_hashes
    
    def get_message(self) -> str:
        """
        Get the commit message.
        
        Returns:
            Commit message
        """
        return self.message
    
    def get_author(self) -> str:
        """
        Get the author information.
        
        Returns:
            Author name and email
        """
        return self.author
    
    def get_timestamp(self) -> int:
        """
        Get the commit timestamp.
        
        Returns:
            Unix timestamp
        """
        return self.timestamp
    
    def format_timestamp(self) -> str:
        """
        Format the timestamp as a readable date.
        
        Returns:
            Formatted date string
        """
        return time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(self.timestamp))
    
    def __str__(self) -> str:
        """
        String representation of the commit.
        
        Returns:
            String showing commit hash, author, and message
        """
        short_hash = self.hash_id[:8] if self.hash_id else 'None'
        return f"Commit({short_hash}... - {self.author.split('<')[0].strip()}: {self.message.split(chr(10))[0]})"
    
    def get_short_hash(self) -> str:
        """
        Get the short version of the commit hash.
        
        Returns:
            First 8 characters of the hash
        """
        return self.hash_id[:8] if self.hash_id else 'None'


# Test the commit functionality
if __name__ == "__main__":
    # Create a test commit
    tree_hash = "a" * 40
    message = "Initial commit\n\nThis is the first commit in the repository."
    author = "John Doe <john@example.com>"
    
    commit = Commit(tree_hash, message, author)
    print(f"Created commit: {commit}")
    
    # Test saving and loading
    saved_hash = commit.save()
    print(f"Saved commit with hash: {saved_hash}")
    
    # Test loading from hash
    loaded_commit = Commit.from_hash(saved_hash)
    print(f"Loaded commit: {loaded_commit}")
    print(f"Message matches: {commit.get_message() == loaded_commit.get_message()}")
