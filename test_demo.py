#!/usr/bin/env python3
"""
Demo script for mini-git

This script demonstrates the basic functionality of our mini-git system
by creating a test repository and performing common Git operations.
"""

import os
import sys
import tempfile
import shutil

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.repository import Repository


def create_test_files(repo_path: str):
    """Create some test files in the repository."""
    
    # Create a simple text file
    with open(os.path.join(repo_path, "hello.txt"), "w") as f:
        f.write("Hello, World!\nThis is a test file for mini-git.\n")
    
    # Create a Python script
    with open(os.path.join(repo_path, "script.py"), "w") as f:
        f.write("""#!/usr/bin/env python3
print("Hello from mini-git!")
print("This is a test script.")
""")
    
    # Make the script executable
    os.chmod(os.path.join(repo_path, "script.py"), 0o755)
    
    # Create a subdirectory with a file
    subdir = os.path.join(repo_path, "docs")
    os.makedirs(subdir, exist_ok=True)
    
    with open(os.path.join(subdir, "README.md"), "w") as f:
        f.write("# Mini Git Demo\n\nThis is a demo of our mini-git system.\n")


def demo_mini_git():
    """Run a demonstration of mini-git functionality."""
    
    print("🚀 Mini Git Demo")
    print("=" * 50)
    
    # Create a temporary directory for our demo
    with tempfile.TemporaryDirectory() as temp_dir:
        print(f"Created temporary directory: {temp_dir}")
        
        # Change to the temporary directory
        original_cwd = os.getcwd()
        os.chdir(temp_dir)
        
        try:
            # Initialize repository
            print("\n1. Initializing repository...")
            repo = Repository.init(".")
            print("✅ Repository initialized")
            
            # Create test files
            print("\n2. Creating test files...")
            create_test_files(".")
            print("✅ Test files created")
            
            # Show initial status
            print("\n3. Initial repository status:")
            repo = Repository(".")
            status = repo.get_status()
            for category, files in status.items():
                if files:
                    print(f"  {category}: {', '.join(files)}")
            
            # Add files to staging
            print("\n4. Adding files to staging area...")
            for file_path in ["hello.txt", "script.py", "docs/README.md"]:
                if repo.add_file(file_path):
                    print(f"  ✅ Added {file_path}")
                else:
                    print(f"  ❌ Failed to add {file_path}")
            
            # Show status after staging
            print("\n5. Status after staging:")
            status = repo.get_status()
            for category, files in status.items():
                if files:
                    print(f"  {category}: {', '.join(files)}")
            
            # Create first commit
            print("\n6. Creating first commit...")
            commit_hash = repo.commit("Initial commit", "Demo User <demo@example.com>")
            if commit_hash:
                print(f"  ✅ Created commit: {commit_hash[:8]}...")
            
            # Show commit history
            print("\n7. Commit history:")
            history = repo.get_commit_history()
            for commit in history:
                print(f"  Commit: {commit['short_hash']}")
                print(f"  Author: {commit['author']}")
                print(f"  Message: {commit['message']}")
                print()
            
            # Modify a file
            print("\n8. Modifying a file...")
            with open("hello.txt", "a") as f:
                f.write("This line was added after the first commit.\n")
            print("  ✅ Modified hello.txt")
            
            # Show status after modification
            print("\n9. Status after modification:")
            status = repo.get_status()
            for category, files in status.items():
                if files:
                    print(f"  {category}: {', '.join(files)}")
            
            # Add and commit the modification
            print("\n10. Staging and committing modification...")
            repo.add_file("hello.txt")
            commit_hash = repo.commit("Add new line to hello.txt", "Demo User <demo@example.com>")
            if commit_hash:
                print(f"  ✅ Created commit: {commit_hash[:8]}...")
            
            # Show final commit history
            print("\n11. Final commit history:")
            history = repo.get_commit_history()
            for commit in history:
                print(f"  Commit: {commit['short_hash']}")
                print(f"  Author: {commit['author']}")
                print(f"  Message: {commit['message']}")
                print()
            
            print("🎉 Demo completed successfully!")
            print("\nThis demonstrates the core functionality of our mini-git system:")
            print("- Repository initialization")
            print("- File staging")
            print("- Commit creation")
            print("- Status tracking")
            print("- Commit history")
            
        finally:
            # Change back to original directory
            os.chdir(original_cwd)


if __name__ == "__main__":
    demo_mini_git()
