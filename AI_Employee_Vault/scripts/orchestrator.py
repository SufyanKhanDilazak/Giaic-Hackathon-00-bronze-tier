#!/usr/bin/env python3
"""
Orchestrator for AI Employee (Bronze Tier)

Master process that coordinates watchers, Claude Code integration, and task management.
This is the "brain" of the AI Employee system.

Usage:
    python orchestrator.py [--vault-path PATH] [--daemon]
"""

import os
import sys
import time
import logging
import subprocess
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict
from dataclasses import dataclass
import json
import re


@dataclass
class TaskStatus:
    """Represents the status of a task"""
    file_name: str
    priority: str
    created: datetime
    status: str  # pending, in_progress, completed, approved, rejected


class Orchestrator:
    """Main orchestrator class for AI Employee"""
    
    def __init__(self, vault_path: str, auto_start_watcher: bool = True):
        self.vault_path = Path(vault_path).absolute()
        self.auto_start_watcher = auto_start_watcher
        
        # Define folders
        self.folders = {
            'inbox': self.vault_path / 'Inbox',
            'needs_action': self.vault_path / 'Needs_Action',
            'in_progress': self.vault_path / 'In_Progress',
            'done': self.vault_path / 'Done',
            'plans': self.vault_path / 'Plans',
            'pending_approval': self.vault_path / 'Pending_Approval',
            'approved': self.vault_path / 'Approved',
            'rejected': self.vault_path / 'Rejected',
            'logs': self.vault_path / 'Logs',
            'briefings': self.vault_path / 'Briefings',
        }
        
        # Ensure all folders exist
        self._ensure_folders()
        
        # Setup logging
        self._setup_logging()
        
        # Process tracking
        self.watcher_process: Optional[subprocess.Popen] = None
        self.running = False
        
        self.logger.info(f"Orchestrator initialized for vault: {self.vault_path}")
    
    def _ensure_folders(self):
        """Ensure all required folders exist"""
        for folder in self.folders.values():
            folder.mkdir(parents=True, exist_ok=True)
    
    def _setup_logging(self):
        """Setup logging configuration"""
        log_dir = self.folders['logs']
        log_file = log_dir / f'orchestrator_{datetime.now().strftime("%Y%m%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('Orchestrator')
    
    def _count_files(self, folder: Path) -> int:
        """Count markdown files in a folder"""
        if not folder.exists():
            return 0
        return len([f for f in folder.iterdir() if f.is_file() and f.suffix == '.md'])
    
    def get_vault_status(self) -> Dict:
        """Get current status of the vault"""
        return {
            'inbox': self._count_files(self.folders['inbox']),
            'needs_action': self._count_files(self.folders['needs_action']),
            'in_progress': self._count_files(self.folders['in_progress']),
            'pending_approval': self._count_files(self.folders['pending_approval']),
            'approved': self._count_files(self.folders['approved']),
            'done': self._count_files(self.folders['done']),
            'timestamp': datetime.now().isoformat(),
        }
    
    def start_watcher(self):
        """Start the file system watcher process"""
        if self.watcher_process and self.watcher_process.poll() is None:
            self.logger.info("Watcher already running")
            return
        
        script_path = Path(__file__).parent / 'filesystem_watcher.py'
        if not script_path.exists():
            self.logger.warning(f"Watcher script not found: {script_path}")
            return
        
        cmd = [sys.executable, str(script_path), '--vault-path', str(self.vault_path)]
        
        self.watcher_process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        self.logger.info(f"Started watcher process (PID: {self.watcher_process.pid})")
    
    def stop_watcher(self):
        """Stop the file system watcher process"""
        if self.watcher_process:
            self.watcher_process.terminate()
            try:
                self.watcher_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.watcher_process.kill()
            self.logger.info("Watcher process stopped")
            self.watcher_process = None
    
    def get_needs_action_items(self) -> List[Path]:
        """Get all items in Needs_Action folder"""
        if not self.folders['needs_action'].exists():
            return []
        return [f for f in self.folders['needs_action'].iterdir() if f.is_file() and f.suffix == '.md']
    
    def get_pending_approvals(self) -> List[Path]:
        """Get all items pending approval"""
        if not self.folders['pending_approval'].exists():
            return []
        return [f for f in self.folders['pending_approval'].iterdir() if f.is_file() and f.suffix == '.md']
    
    def move_to_done(self, source_path: Path):
        """Move a file to Done folder"""
        if source_path.exists():
            dest = self.folders['done'] / source_path.name
            shutil.move(str(source_path), str(dest))
            self.logger.info(f"Moved {source_path.name} to Done")
            self._log_action('move_to_done', str(source_path))
    
    def move_to_in_progress(self, source_path: Path):
        """Move a file to In_Progress folder"""
        if source_path.exists():
            dest = self.folders['in_progress'] / source_path.name
            shutil.move(str(source_path), str(dest))
            self.logger.info(f"Moved {source_path.name} to In_Progress")
            self._log_action('move_to_in_progress', str(source_path))
    
    def _log_action(self, action_type: str, details: str):
        """Log an action to the audit log"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'actor': 'orchestrator',
            'details': details,
        }
        
        log_file = self.folders['logs'] / f'actions_{datetime.now().strftime("%Y%m%d")}.jsonl'
        
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def update_dashboard(self):
        """Update the Dashboard.md with current status"""
        dashboard_path = self.vault_path / 'Dashboard.md'

        if not dashboard_path.exists():
            self.logger.warning("Dashboard.md not found")
            return

        status = self.get_vault_status()
        timestamp = datetime.now()

        # Read current dashboard
        with open(dashboard_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # Update lines
        new_lines = []
        for line in lines:
            # Update timestamp
            if line.startswith('last_updated:'):
                new_lines.append(f'last_updated: {timestamp.isoformat()}\n')
            # Update Done count
            elif '**Completed (Done)**' in line:
                done_count = status['done']
                done_status = '🟢 Ready' if done_count == 0 else f'🟡 {done_count} items'
                new_lines.append(f'| **Completed (Done)** | {done_count} | {done_status} |\n')
            # Update other status counts
            elif '**Items in Inbox**' in line:
                new_lines.append(f'| **Items in Inbox** | {status["inbox"]} | {"🟢 Empty" if status["inbox"] == 0 else "🟡 Active"} |\n')
            elif '**Needs Action**' in line and 'Metric' not in line:
                new_lines.append(f'| **Needs Action** | {status["needs_action"]} | {"🟢 Empty" if status["needs_action"] == 0 else "🟡 Active"} |\n')
            elif '**Pending Approval**' in line:
                new_lines.append(f'| **Pending Approval** | {status["pending_approval"]} | {"🟢 Empty" if status["pending_approval"] == 0 else "🟡 Active"} |\n')
            elif '**In Progress**' in line:
                new_lines.append(f'| **In Progress** | {status["in_progress"]} | {"🟢 Empty" if status["in_progress"] == 0 else "🟡 Active"} |\n')
            # Update Agent Status
            elif '| File Watcher |' in line:
                new_lines.append(f'| File Watcher | 🟢 Running | {timestamp.strftime("%H:%M")} | Monitoring drop folder |\n')
            elif '| Qwen |' in line:
                new_lines.append('| Qwen | 🟢 Available | - | Ready for prompts |\n')
            elif '| Orchestrator |' in line:
                new_lines.append(f'| Orchestrator | 🟢 Running | {timestamp.strftime("%H:%M")} | Monitoring |\n')
            # Update System Status section
            elif '| Orchestrator | 🟢 Running | PID:' in line:
                new_lines.append(f'| Orchestrator | 🟢 Running | PID: {os.getpid()} |\n')
            elif '| File Watcher | 🟢 Running |' in line or '| File Watcher | 🔴 Stopped |' in line:
                watcher_status = '🟢 Running' if self.watcher_process else '🔴 Stopped'
                watcher_pid = f'PID: {self.watcher_process.pid}' if self.watcher_process else 'N/A'
                new_lines.append(f'| File Watcher | {watcher_status} | {watcher_pid} |\n')
            elif '| Items in Inbox |' in line and 'Metric' not in line:
                new_lines.append(f'| Items in Inbox | {"🟢" if status["inbox"] == 0 else "🟡"} | {status["inbox"]} files |\n')
            elif '| Needs Action |' in line and 'Metric' not in line:
                new_lines.append(f'| Needs Action | {"🟢" if status["needs_action"] == 0 else "🟡"} | {status["needs_action"]} items |\n')
            elif '| Pending Approval |' in line and 'Metric' not in line:
                new_lines.append(f'| Pending Approval | {"🟢" if status["pending_approval"] == 0 else "🟠"} | {status["pending_approval"]} items |\n')
            elif '| Last Check |' in line:
                new_lines.append(f'| Last Check | ℹ️ | {timestamp.strftime("%Y-%m-%d %H:%M:%S")} |\n')
            else:
                new_lines.append(line)

        # Write updated dashboard
        with open(dashboard_path, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)

        self.logger.info("Dashboard updated")
    
    def generate_qwen_prompt(self) -> str:
        """Generate a prompt for Qwen to process pending items"""
        needs_action = self.get_needs_action_items()
        pending_approval = self.get_pending_approvals()
        
        prompt_parts = []
        
        prompt_parts.append("""# AI Employee Task Processing

You are the AI Employee assistant powered by Qwen. Process the following tasks according to the Company Handbook.

## Current Status
""")
        
        if needs_action:
            prompt_parts.append(f"\n### Items Needing Action ({len(needs_action)} items)\n")
            for item in needs_action:
                with open(item, 'r', encoding='utf-8') as f:
                    content = f.read(500)
                prompt_parts.append(f"\n**{item.name}**:\n{content[:300]}...\n")
        else:
            prompt_parts.append("\n✅ No items currently need action.\n")
        
        if pending_approval:
            prompt_parts.append(f"\n### Pending Your Approval ({len(pending_approval)} items)\n")
            prompt_parts.append("These items require human approval. They are in /Pending_Approval/\n")
            for item in pending_approval:
                prompt_parts.append(f"- {item.name}\n")
        else:
            prompt_parts.append("\n✅ No items pending approval.\n")
        
        prompt_parts.append("""
## Your Tasks

1. **Review** items in Needs_Action
2. **Create** a Plan.md for each item with:
   - Objective
   - Steps (as checkboxes)
   - Any approvals needed
3. **Move** processed items to In_Progress (or create the folder if needed)
4. **Update** the Dashboard with summary

## Rules
- Always follow the Company Handbook
- Request approval for sensitive actions
- Log all decisions
- Be concise and action-oriented

---
*Generated by Orchestrator for Qwen*
""")
        
        return ''.join(prompt_parts)
    
    def run_qwen_processing(self):
        """
        Generate a prompt for Qwen to process pending items.
        This creates a prompt file that you can copy/paste to Qwen.
        """
        prompt = self.generate_qwen_prompt()
        
        # Save prompt to a file for Qwen to read
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        prompt_file = self.folders['plans'] / f'qwen_prompt_{timestamp}.md'
        
        with open(prompt_file, 'w', encoding='utf-8') as f:
            f.write(prompt)
        
        self.logger.info(f"Generated Qwen prompt: {prompt_file.name}")
        
        # Print instructions for user
        print("\n" + "="*60)
        print("QWEN PROCESSING READY")
        print("="*60)
        print(f"\nPrompt file created: {prompt_file}")
        print("\nTo process with Qwen:")
        print(f"\n  1. Read the file: type {prompt_file}")
        print(f"  2. Copy the content")
        print(f"  3. Paste to Qwen with: 'Process these tasks'")
        print("\nOr simply ask Qwen: 'Read the qwen prompt and process the tasks'")
        print("="*60 + "\n")
        
        return prompt_file
    
    def check_approved_actions(self):
        """Check for approved actions and process them"""
        approved = self.folders['approved'].iterdir() if self.folders['approved'].exists() else []
        
        for item in approved:
            if item.is_file() and item.suffix == '.md':
                self.logger.info(f"Approved action ready: {item.name}")
                # In Bronze tier, we just notify - actual execution requires MCP setup
                print(f"\n✅ Approved action ready for execution: {item.name}")
                print("   (Qwen will help execute when you provide approval)")
                self.move_to_done(item)
    
    def run_once(self):
        """Run a single orchestration cycle"""
        self.logger.info("Running orchestration cycle...")
        
        # Update dashboard
        self.update_dashboard()
        
        # Check for items to process
        needs_action = self.get_needs_action_items()
        
        if needs_action:
            self.logger.info(f"Found {len(needs_action)} items needing action")
            self.run_qwen_processing()
        else:
            self.logger.info("No items need action")
        
        # Check approved actions
        self.check_approved_actions()
        
        self.logger.info("Orchestration cycle complete")
    
    def run_daemon(self, check_interval: int = 30):
        """Run as a daemon process"""
        self.logger.info(f"Starting Orchestrator daemon (interval: {check_interval}s)")
        self.running = True
        
        # Start watcher if configured
        if self.auto_start_watcher:
            self.start_watcher()
        
        try:
            while self.running:
                self.run_once()
                time.sleep(check_interval)
        except KeyboardInterrupt:
            self.logger.info("Orchestrator stopped by user")
        finally:
            self.stop_watcher()
            self.running = False
    
    def status(self):
        """Print current status"""
        status = self.get_vault_status()
        
        print("\n" + "="*50)
        print("AI EMPLOYEE ORCHESTRATOR STATUS (Qwen Edition)")
        print("="*50)
        print(f"\nVault: {self.vault_path}")
        print(f"\nFolder Contents:")
        print(f"  Inbox:          {status['inbox']} files")
        print(f"  Needs Action:   {status['needs_action']} files")
        print(f"  In Progress:    {status['in_progress']} files")
        print(f"  Pending Approval: {status['pending_approval']} files")
        print(f"  Approved:       {status['approved']} files")
        print(f"  Done:           {status['done']} files")
        print(f"\nWatcher: {'Running' if self.watcher_process else 'Stopped'}")
        print(f"Last Check: {status['timestamp']}")
        print("="*50 + "\n")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='AI Employee Orchestrator')
    parser.add_argument(
        '--vault-path',
        type=str,
        default=os.environ.get('VAULT_PATH', '.'),
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=30,
        help='Check interval in seconds (daemon mode)'
    )
    parser.add_argument(
        '--daemon',
        action='store_true',
        help='Run as daemon (continuous mode)'
    )
    parser.add_argument(
        '--status',
        action='store_true',
        help='Show current status and exit'
    )
    parser.add_argument(
        '--no-watcher',
        action='store_true',
        help='Do not auto-start the file watcher'
    )
    parser.add_argument(
        '--process',
        action='store_true',
        help='Generate Qwen prompt for processing'
    )
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path).absolute()
    
    if not vault_path.exists():
        print(f"Error: Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    orchestrator = Orchestrator(str(vault_path), auto_start_watcher=not args.no_watcher)
    
    if args.status:
        orchestrator.status()
    elif args.process:
        orchestrator.run_qwen_processing()
    elif args.daemon:
        orchestrator.run_daemon(args.interval)
    else:
        orchestrator.run_once()


if __name__ == '__main__':
    main()
