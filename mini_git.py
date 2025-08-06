#!/usr/bin/env python3
"""
Mini Git - Lightweight Version Control System

A simplified command-line version control system that demonstrates
the core concepts of Git with features like add, commit, log, status, and diff.
"""

import sys
import argparse
import os
from typing import Optional

# Add the current directory to Python path so we can import our modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.repository import Repository
from utils.file_utils import is_git_repository


def init_command(args) -> int:
    """
    Initialize a new Git repository.
    
    Args:
        args: Command line arguments
        
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        repo = Repository.init(args.path)
        print(f"Initialized empty Git repository in {os.path.abspath(args.path)}/.git")
        return 0
    except Exception as e:
        print(f"Error initializing repository: {e}")
        return 1


def add_command(args) -> int:
    """
    Add files to the staging area.
    
    Args:
        args: Command line arguments
        
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        # Check if we're in a repository
        if not is_git_repository():
            print("Error: Not a Git repository")
            print("Run 'python mini_git.py init' to initialize a repository")
            return 1
        
        repo = Repository()
        
        if args.files:
            # Add specific files
            success_count = 0
            for file_path in args.files:
                if repo.add_file(file_path):
                    print(f"Added {file_path}")
                    success_count += 1
                else:
                    print(f"Failed to add {file_path}")
            
            print(f"Added {success_count} file(s) to staging area")
        else:
            # Add all files (simplified - in real Git this would be more complex)
            print("Adding all files to staging area...")
            # This is a simplified implementation
            # In a real implementation, you'd want to handle directories and patterns
        
        return 0
    except Exception as e:
        print(f"Error adding files: {e}")
        return 1


def commit_command(args) -> int:
    """
    Create a new commit with staged changes.
    
    Args:
        args: Command line arguments
        
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        # Check if we're in a repository
        if not is_git_repository():
            print("Error: Not a Git repository")
            print("Run 'python mini_git.py init' to initialize a repository")
            return 1
        
        repo = Repository()
        
        # Get commit message
        message = args.message
        if not message:
            message = input("Enter commit message: ")
            if not message:
                print("Error: Commit message cannot be empty")
                return 1
        
        # Create commit
        commit_hash = repo.commit(message, args.author)
        
        if commit_hash:
            print(f"Created commit {commit_hash[:8]}...")
            return 0
        else:
            return 1
            
    except Exception as e:
        print(f"Error creating commit: {e}")
        return 1


def status_command(args) -> int:
    """
    Show the status of the working directory.
    
    Args:
        args: Command line arguments
        
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        # Check if we're in a repository
        if not is_git_repository():
            print("Error: Not a Git repository")
            print("Run 'python mini_git.py init' to initialize a repository")
            return 1
        
        repo = Repository()
        status = repo.get_status()
        
        print("Repository Status:")
        print("==================")
        
        if status['staged']:
            print("\nStaged for commit:")
            for file in status['staged']:
                print(f"  {file}")
        
        if status['modified']:
            print("\nModified but not staged:")
            for file in status['modified']:
                print(f"  {file}")
        
        if status['untracked']:
            print("\nUntracked files:")
            for file in status['untracked']:
                print(f"  {file}")
        
        if status['deleted']:
            print("\nDeleted files:")
            for file in status['deleted']:
                print(f"  {file}")
        
        if not any(status.values()):
            print("\nWorking directory clean")
        
        return 0
    except Exception as e:
        print(f"Error getting status: {e}")
        return 1


def log_command(args) -> int:
    """
    Show commit history.
    
    Args:
        args: Command line arguments
        
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        # Check if we're in a repository
        if not is_git_repository():
            print("Error: Not a Git repository")
            print("Run 'python mini_git.py init' to initialize a repository")
            return 1
        
        repo = Repository()
        history = repo.get_commit_history(args.count)
        
        if not history:
            print("No commits yet")
            return 0
        
        print("Commit History:")
        print("===============")
        
        for commit in history:
            print(f"\nCommit: {commit['short_hash']}")
            print(f"Author: {commit['author']}")
            print(f"Date:   {commit['formatted_time']}")
            print(f"Message: {commit['message']}")
        
        return 0
    except Exception as e:
        print(f"Error getting commit history: {e}")
        return 1


def diff_command(args) -> int:
    """
    Show differences between working directory and last commit.
    
    Args:
        args: Command line arguments
        
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        # Check if we're in a repository
        if not is_git_repository():
            print("Error: Not a Git repository")
            print("Run 'python mini_git.py init' to initialize a repository")
            return 1
        
        repo = Repository()
        diff_output = repo.get_diff(args.file)
        print(diff_output)
        
        return 0
    except Exception as e:
        print(f"Error getting diff: {e}")
        return 1


def main():
    """
    Main entry point for the mini-git CLI.
    """
    parser = argparse.ArgumentParser(
        description="Mini Git - Lightweight Version Control System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python mini_git.py init                    # Initialize a new repository
  python mini_git.py add file.txt           # Stage a file
  python mini_git.py commit -m "message"    # Create a commit
  python mini_git.py status                 # Show repository status
  python mini_git.py log                    # Show commit history
  python mini_git.py diff                   # Show changes
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Init command
    init_parser = subparsers.add_parser('init', help='Initialize a new repository')
    init_parser.add_argument('path', nargs='?', default='.', help='Repository path')
    
    # Add command
    add_parser = subparsers.add_parser('add', help='Add files to staging area')
    add_parser.add_argument('files', nargs='*', help='Files to add')
    
    # Commit command
    commit_parser = subparsers.add_parser('commit', help='Create a new commit')
    commit_parser.add_argument('-m', '--message', help='Commit message')
    commit_parser.add_argument('-a', '--author', default='Unknown <unknown@example.com>',
                              help='Author information')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Show repository status')
    
    # Log command
    log_parser = subparsers.add_parser('log', help='Show commit history')
    log_parser.add_argument('-n', '--count', type=int, default=10,
                           help='Number of commits to show')
    
    # Diff command
    diff_parser = subparsers.add_parser('diff', help='Show changes')
    diff_parser.add_argument('file', nargs='?', help='Specific file to diff')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Dispatch to appropriate command handler
    command_handlers = {
        'init': init_command,
        'add': add_command,
        'commit': commit_command,
        'status': status_command,
        'log': log_command,
        'diff': diff_command
    }
    
    handler = command_handlers.get(args.command)
    if handler:
        return handler(args)
    else:
        print(f"Unknown command: {args.command}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
