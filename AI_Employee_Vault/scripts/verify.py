#!/usr/bin/env python3
"""
Verification Script for AI Employee (Bronze Tier)

Run this script to verify that all components are properly set up and working.

Usage:
    python scripts/verify.py
"""

import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime


class Colors:
    """ANSI color codes for terminal output (disabled for Windows compatibility)"""
    GREEN = ''
    RED = ''
    YELLOW = ''
    BLUE = ''
    RESET = ''
    BOLD = ''


def print_header(text):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text:^60}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}\n")


def print_check(name, passed, message=None):
    """Print check result with ASCII characters for Windows compatibility"""
    status = "[PASS]" if passed else "[FAIL]"
    print(f"  {status} - {name}")
    if message and not passed:
        print(f"         -> {message}")
    return passed


class Verifier:
    """Verification checker for AI Employee setup"""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path).absolute()
        self.passed = 0
        self.failed = 0
        self.warnings = 0
    
    def check_folder_structure(self):
        """Verify all required folders exist"""
        print_header("Checking Folder Structure")
        
        required_folders = [
            'Inbox',
            'Needs_Action',
            'In_Progress',
            'Done',
            'Plans',
            'Pending_Approval',
            'Approved',
            'Rejected',
            'Logs',
            'Briefings',
            'Invoices',
            'Accounting',
        ]
        
        for folder in required_folders:
            path = self.vault_path / folder
            exists = path.exists() and path.is_dir()
            if print_check(f"Folder: {folder}/", exists):
                self.passed += 1
            else:
                self.failed += 1

    def check_core_files(self):
        """Verify all required files exist"""
        print_header("Checking Core Files")
        
        required_files = [
            ('Dashboard.md', 'Main status dashboard'),
            ('Company_Handbook.md', 'Rules of engagement'),
            ('Business_Goals.md', 'Objectives and metrics'),
            ('README.md', 'Documentation'),
            ('requirements.txt', 'Python dependencies'),
        ]
        
        for filename, description in required_files:
            path = self.vault_path / filename
            exists = path.exists() and path.is_file()
            if print_check(f"{filename} ({description})", exists, f"File not found: {path}"):
                self.passed += 1
            else:
                self.failed += 1
    
    def check_scripts(self):
        """Verify all scripts exist and are valid"""
        print_header("Checking Scripts")
        
        scripts_dir = self.vault_path / 'scripts'
        
        required_scripts = [
            ('filesystem_watcher.py', 'File monitoring script'),
            ('orchestrator.py', 'Master orchestration script'),
        ]
        
        for filename, description in required_scripts:
            path = scripts_dir / filename
            exists = path.exists() and path.is_file()
            if print_check(f"{filename} ({description})", exists):
                self.passed += 1
                
                # Try to parse the Python file
                if exists:
                    try:
                        with open(path, 'r', encoding='utf-8') as f:
                            compile(f.read(), str(path), 'exec')
                        print_check(f"    -> Syntax valid", True)
                        self.passed += 1
                    except SyntaxError as e:
                        print_check(f"    -> Syntax valid", False)
                        self.failed += 1
                    except UnicodeDecodeError:
                        # File has different encoding, skip syntax check
                        print_check(f"    -> Syntax check skipped (encoding)", True)
                        self.passed += 1
            else:
                self.failed += 1
    
    def check_claude_config(self):
        """Verify Qwen-related configuration"""
        print_header("Checking Qwen Configuration")
        
        # Check .qwen directory (if exists)
        qwen_dir = self.vault_path / '.qwen'
        exists = qwen_dir.exists() and qwen_dir.is_dir()
        if print_check(".qwen/ directory (optional)", exists):
            self.passed += 1
        else:
            self.passed += 1  # Not required, just informational
            print("         -> Not required for Qwen")
    
    def check_python_deps(self):
        """Verify Python dependencies"""
        print_header("Checking Python Dependencies")
        
        # Check Python version
        try:
            version = sys.version_info
            is_valid = version.major >= 3 and version.minor >= 8
            if print_check(f"Python version (3.{version.minor}.{version.micro})", is_valid, "Python 3.8+ required"):
                self.passed += 1
            else:
                self.failed += 1
        except Exception as e:
            print_check("Python version", False, str(e))
            self.failed += 1
        
        # Check watchdog
        try:
            import watchdog
            if print_check("watchdog library", True):
                self.passed += 1
            else:
                self.failed += 1
        except ImportError:
            if print_check("watchdog library", False, "Install: pip install watchdog"):
                self.passed += 1
            else:
                self.failed += 1
    
    def check_claude_code(self):
        """Verify Qwen availability (informational)"""
        print_header("Checking Qwen Availability")
        
        print("         -> Qwen is accessed via API or local deployment")
        print("         -> No CLI tool required")
        self.passed += 1
    
    def check_env_file(self):
        """Verify environment configuration"""
        print_header("Checking Environment Configuration")
        
        env_example = self.vault_path / '.env.example'
        env_file = self.vault_path / '.env'
        
        # Check .env.example exists
        exists = env_example.exists() and env_example.is_file()
        if print_check(".env.example (template)", exists):
            self.passed += 1
        else:
            self.failed += 1
        
        # Check .env exists (warning if not)
        exists = env_file.exists() and env_file.is_file()
        if exists:
            print_check(".env (configuration)", True)
            self.passed += 1
        else:
            print_check(".env (configuration)", False, "Copy .env.example to .env")
            self.failed += 1
            print("         -> Run: copy .env.example .env")
    
    def run_functional_test(self):
        """Run a functional test of the watcher"""
        print_header("Running Functional Test")
        
        # Create a test file
        inbox = self.vault_path / 'Inbox'
        test_file = inbox / f'test_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt'
        
        try:
            test_file.write_text("Test content for AI Employee verification")
            print_check("Created test file in Inbox/", True)
            self.passed += 1
            
            # Run watcher once
            watcher_script = self.vault_path / 'scripts' / 'filesystem_watcher.py'
            result = subprocess.run(
                [sys.executable, str(watcher_script), '--vault-path', str(self.vault_path), '--once'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                print_check("Watcher executed successfully", True)
                self.passed += 1
            else:
                print_check("Watcher executed successfully", False, result.stderr)
                self.failed += 1
            
            # Check if action file was created
            needs_action = self.vault_path / 'Needs_Action'
            action_files = list(needs_action.glob('FILE_*.md'))
            
            if action_files:
                print_check("Action file created in Needs_Action/", True)
                self.passed += 1
                
                # Cleanup test files
                test_file.unlink(missing_ok=True)
                for f in action_files:
                    f.unlink(missing_ok=True)
                print_check("Test files cleaned up", True)
            else:
                print_check("Action file created", False, "Watcher may not have processed file")
                self.failed += 1
                
        except Exception as e:
            print_check("Functional test", False, str(e))
            self.failed += 1
    
    def print_summary(self):
        """Print verification summary"""
        print_header("Verification Summary")
        
        total = self.passed + self.failed
        success_rate = (self.passed / total * 100) if total > 0 else 0
        
        print(f"  Total Checks: {total}")
        print(f"  {Colors.GREEN}Passed: {self.passed}{Colors.RESET}")
        print(f"  {Colors.RED}Failed: {self.failed}{Colors.RESET}")
        print(f"  Success Rate: {success_rate:.1f}%")
        
        print(f"\n{'='*60}")
        
        if self.failed == 0:
            print("  [ALL CHECKS PASSED] System is ready.")
        elif success_rate >= 80:
            print("  [MOST CHECKS PASSED] Review failures above.")
        else:
            print("  [MULTIPLE FAILURES] Please fix issues before proceeding.")
        
        print(f"{'='*60}\n")
    
    def run_all(self):
        """Run all verification checks"""
        print(f"\n{Colors.BOLD}AI Employee - Bronze Tier Verification{Colors.RESET}")
        print(f"Vault: {self.vault_path}")
        print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        self.check_folder_structure()
        self.check_core_files()
        self.check_scripts()
        self.check_claude_config()
        self.check_python_deps()
        self.check_claude_code()
        self.check_env_file()
        self.run_functional_test()
        self.print_summary()
        
        return self.failed == 0


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Verify AI Employee setup')
    parser.add_argument(
        '--vault-path',
        type=str,
        default=os.environ.get('VAULT_PATH', '.'),
        help='Path to Obsidian vault'
    )
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path).absolute()
    
    if not vault_path.exists():
        print(f"{Colors.RED}Error: Vault path does not exist: {vault_path}{Colors.RESET}")
        sys.exit(1)
    
    verifier = Verifier(str(vault_path))
    success = verifier.run_all()
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
