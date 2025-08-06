#!/usr/bin/env python3
"""
Repository management for mini-git

This module provides the main Repository class that manages the Git repository,
including initialization, commit history, and branch management.
"""

import os
import json
from typing import Optional, List, Dict
from utils.file_utils import ensure_directory_exists, is_git_repository
from .index import Index
from .commit import Commit
from .tree import Tree


class Repository:
    """
    Represents a Git repository.
    
    The repository manages:
    - Repository initialization
    - Commit history
    - Current branch and HEAD
    - Working directory state
    """
    
    def __init__(self, path: str = "."):
        """
        Initialize a repository.
        
        Args:
            path: Path to the repository root
        """
        self.path = os.path.abspath(path)
        self.git_dir = os.path.join(self.path, ".git")
        self.head_path = os.path.join(self.git_dir, "HEAD")
        self.refs_dir = os.path.join(self.git_dir, "refs")
        self.objects_dir = os.path.join(self.git_dir, "objects")
        
        # Initialize components
        self.index = Index(self.path)
        self.current_branch = "main"
        self.head_commit = None
        
        # Load repository state
        self._load_head()
    
    @classmethod
    def init(cls, path: str = ".") -> 'Repository':
        """
        Initialize a new Git repository.
        
        Args:
            path: Path where to create the repository
            
        Returns:
            Repository object
        """
        repo_path = os.path.abspath(path)
        git_dir = os.path.join(repo_path, ".git")
        
        # Create .git directory structure
        ensure_directory_exists(git_dir)
        ensure_directory_exists(os.path.join(git_dir, "objects"))
        ensure_directory_exists(os.path.join(git_dir, "refs"))
        ensure_directory_exists(os.path.join(git_dir, "refs", "heads"))
        
        # Create initial HEAD file
        head_content = "ref: refs/heads/main\n"
        with open(os.path.join(git_dir, "HEAD"), 'w') as f:
            f.write(head_content)
        
        print(f"Initialized empty Git repository in {git_dir}")
        return cls(repo_path)
    
    def _load_head(self) -> None:
        """
        Load the current HEAD commit.
        """
        try:
            with open(self.head_path, 'r') as f:
                head_content = f.read().strip()
            
            if head_content.startswith("ref: "):
                # HEAD points to a branch
                ref_path = head_content[5:]  # Remove "ref: " prefix
                ref_file = os.path.join(self.git_dir, ref_path)
                
                if os.path.exists(ref_file):
                    with open(ref_file, 'r') as f:
                        commit_hash = f.read().strip()
                    self.head_commit = commit_hash
                else:
                    self.head_commit = None
            else:
                # HEAD points directly to a commit
                self.head_commit = head_content
                
        except FileNotFoundError:
            self.head_commit = None
    
    def _save_head(self) -> None:
        """
        Save the current HEAD commit.
        """
        ensure_directory_exists(os.path.dirname(self.head_path))
        
        with open(self.head_path, 'w') as f:
            f.write(f"ref: refs/heads/{self.current_branch}\n")
        
        # Save branch reference
        branch_file = os.path.join(self.git_dir, "refs", "heads", self.current_branch)
        ensure_directory_exists(os.path.dirname(branch_file))
        
        if self.head_commit:
            with open(branch_file, 'w') as f:
                f.write(self.head_commit + '\n')
    
    def get_head_commit(self) -> Optional[str]:
        """
        Get the current HEAD commit hash.
        
        Returns:
            SHA-1 hash of HEAD commit, or None if no commits exist
        """
        return self.head_commit
    
    def get_current_branch(self) -> str:
        """
        Get the current branch name.
        
        Returns:
            Current branch name
        """
        return self.current_branch
    
    def add_file(self, file_path: str) -> bool:
        """
        Add a file to the staging area.
        
        Args:
            file_path: Path to the file to stage
            
        Returns:
            True if file was staged successfully, False otherwise
        """
        return self.index.add_file(file_path)
    
    def commit(self, message: str, author: str = "Unknown <unknown@example.com>") -> Optional[str]:
        """
        Create a new commit with staged changes.
        
        Args:
            message: Commit message
            author: Author information
            
        Returns:
            SHA-1 hash of the new commit, or None if no changes to commit
        """
        staged_files = self.index.get_staged_files()
        
        if not staged_files:
            print("No changes staged for commit")
            return None
        
        # Create tree from staged files
        tree_hash = self.index.create_tree_from_staged()
        
        # Create commit
        parent_hashes = []
        if self.head_commit:
            parent_hashes.append(self.head_commit)
        
        commit = Commit(tree_hash, message, author, parent_hashes)
        commit_hash = commit.save()
        
        # Update HEAD
        self.head_commit = commit_hash
        self._save_head()
        
        # Clear staging area
        self.index.clear()
        
        print(f"Committed {len(staged_files)} files")
        print(f"Commit hash: {commit_hash}")
        
        return commit_hash
    
    def get_commit_history(self, max_count: int = 10) -> List[Dict]:
        """
        Get commit history.
        
        Args:
            max_count: Maximum number of commits to return
            
        Returns:
            List of commit information dictionaries
        """
        commits = []
        current_hash = self.head_commit
        count = 0
        
        while current_hash and count < max_count:
            try:
                commit = Commit.from_hash(current_hash)
                commits.append({
                    'hash': commit.get_hash(),
                    'short_hash': commit.get_short_hash(),
                    'author': commit.get_author(),
                    'message': commit.get_message(),
                    'timestamp': commit.get_timestamp(),
                    'formatted_time': commit.format_timestamp()
                })
                
                # Move to parent
                parent_hashes = commit.get_parent_hashes()
                current_hash = parent_hashes[0] if parent_hashes else None
                count += 1
                
            except Exception as e:
                print(f"Error reading commit {current_hash}: {e}")
                break
        
        return commits
    
    def get_status(self) -> Dict[str, List[str]]:
        """
        Get the current status of the repository.
        
        Returns:
            Dictionary with 'staged', 'modified', 'untracked', and 'deleted' lists
        """
        all_statuses = self.index.get_all_statuses()
        
        status = {
            'staged': [],
            'modified': [],
            'untracked': [],
            'deleted': []
        }
        
        for file_path, file_status in all_statuses.items():
            status[file_status].append(file_path)
        
        return status
    
    def get_diff(self, file_path: Optional[str] = None) -> str:
        """
        Get diff between working directory and last commit.
        
        Args:
            file_path: Optional specific file to diff
            
        Returns:
            Diff output as string
        """
        # This is a simplified diff implementation
        # In a real implementation, you'd want more sophisticated diffing
        
        if not self.head_commit:
            return "No commits to compare against"
        
        status = self.get_status()
        
        if file_path:
            # Diff specific file
            if file_path in status['modified']:
                return f"Modified: {file_path}"
            elif file_path in status['untracked']:
                return f"Untracked: {file_path}"
            elif file_path in status['deleted']:
                return f"Deleted: {file_path}"
            else:
                return f"No changes in {file_path}"
        else:
            # Diff all files
            lines = []
            
            if status['modified']:
                lines.append("Modified files:")
                for file in status['modified']:
                    lines.append(f"  {file}")
            
            if status['untracked']:
                lines.append("Untracked files:")
                for file in status['untracked']:
                    lines.append(f"  {file}")
            
            if status['deleted']:
                lines.append("Deleted files:")
                for file in status['deleted']:
                    lines.append(f"  {file}")
            
            if not any(status.values()):
                lines.append("No changes")
            
            return '\n'.join(lines)
    
    def is_repository(self) -> bool:
        """
        Check if this is a valid Git repository.
        
        Returns:
            True if this is a valid repository, False otherwise
        """
        return is_git_repository(self.path)


# Test the repository functionality
if __name__ == "__main__":
    # Test repository initialization
    repo = Repository.init("test_repo")
    print(f"Repository initialized: {repo.is_repository()}")
    
    # Test status
    status = repo.get_status()
    print(f"Initial status: {status}")
    
    # Test commit history
    history = repo.get_commit_history()
    print(f"Commit history: {history}")
