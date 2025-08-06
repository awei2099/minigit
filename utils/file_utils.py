#!/usr/bin/env python3
"""
File utilities for mini-git

This module provides file system operations needed for Git-like functionality.
"""

import os
import shutil
from pathlib import Path
from typing import List, Dict, Set


def ensure_directory_exists(directory: str) -> None:
    """
    Create a directory if it doesn't exist.
    
    Args:
        directory: Path to the directory to create
    """
    os.makedirs(directory, exist_ok=True)


def is_git_repository(path: str = ".") -> bool:
    """
    Check if a directory is a Git repository.
    
    A Git repository contains a .git directory with specific subdirectories.
    
    Args:
        path: Path to check
        
    Returns:
        True if the path is a Git repository, False otherwise
    """
    git_dir = os.path.join(path, ".git")
    if not os.path.exists(git_dir):
        return False
    
    # Check for essential Git directories
    required_dirs = ["objects", "refs"]
    for required_dir in required_dirs:
        if not os.path.exists(os.path.join(git_dir, required_dir)):
            return False
    
    return True


def get_working_directory_files(repo_path: str = ".") -> Set[str]:
    """
    Get all files in the working directory (excluding .git directory).
    
    Args:
        repo_path: Path to the repository root
        
    Returns:
        Set of file paths relative to repository root
    """
    files = set()
    git_dir = os.path.join(repo_path, ".git")
    
    for root, dirs, filenames in os.walk(repo_path):
        # Skip .git directory
        if ".git" in dirs:
            dirs.remove(".git")
        
        for filename in filenames:
            # Get relative path from repository root
            full_path = os.path.join(root, filename)
            relative_path = os.path.relpath(full_path, repo_path)
            files.add(relative_path)
    
    return files


def read_file_content(file_path: str) -> str:
    """
    Read the content of a file.
    
    Args:
        file_path: Path to the file
        
    Returns:
        File content as string
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {file_path}")
    except Exception as e:
        raise Exception(f"Error reading file {file_path}: {e}")


def write_file_content(file_path: str, content: str) -> None:
    """
    Write content to a file.
    
    Args:
        file_path: Path to the file
        content: Content to write
    """
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)


def copy_file(src: str, dst: str) -> None:
    """
    Copy a file from source to destination.
    
    Args:
        src: Source file path
        dst: Destination file path
    """
    # Create destination directory if it doesn't exist
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    
    shutil.copy2(src, dst)


def delete_file(file_path: str) -> None:
    """
    Delete a file.
    
    Args:
        file_path: Path to the file to delete
    """
    try:
        os.remove(file_path)
    except FileNotFoundError:
        pass  # File doesn't exist, which is fine


def get_file_mode(file_path: str) -> str:
    """
    Get the file mode (permissions) as a string.
    
    Args:
        file_path: Path to the file
        
    Returns:
        File mode as string (e.g., "100644" for regular file)
    """
    try:
        stat = os.stat(file_path)
        # Convert to octal and get last 6 digits (mode without file type)
        mode = oct(stat.st_mode)[-6:]
        return mode
    except FileNotFoundError:
        return "100644"  # Default mode for regular file


def is_executable(file_path: str) -> bool:
    """
    Check if a file is executable.
    
    Args:
        file_path: Path to the file
        
    Returns:
        True if the file is executable, False otherwise
    """
    try:
        return os.access(file_path, os.X_OK)
    except FileNotFoundError:
        return False


def normalize_path(path: str) -> str:
    """
    Normalize a file path (resolve relative paths, remove redundant separators).
    
    Args:
        path: Path to normalize
        
    Returns:
        Normalized path
    """
    return os.path.normpath(path)


def get_relative_path(path: str, base_path: str) -> str:
    """
    Get the relative path from base_path to path.
    
    Args:
        path: Target path
        base_path: Base path
        
    Returns:
        Relative path from base_path to path
    """
    return os.path.relpath(path, base_path)


def list_directory_contents(directory: str) -> List[str]:
    """
    List all files and directories in a directory.
    
    Args:
        directory: Path to the directory
        
    Returns:
        List of file and directory names
    """
    try:
        return os.listdir(directory)
    except FileNotFoundError:
        return []


def file_exists(file_path: str) -> bool:
    """
    Check if a file exists.
    
    Args:
        file_path: Path to the file
        
    Returns:
        True if the file exists, False otherwise
    """
    return os.path.isfile(file_path)


def directory_exists(directory: str) -> bool:
    """
    Check if a directory exists.
    
    Args:
        directory: Path to the directory
        
    Returns:
        True if the directory exists, False otherwise
    """
    return os.path.isdir(directory)
