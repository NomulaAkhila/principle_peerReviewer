#!/usr/bin/env python3
"""
Automated Peer Review Workflow for Windsurf
Implements comprehensive code analysis for both committed and uncommitted changes
"""

import os
import sys
import subprocess
import json
import re
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class ChangeInfo:
    """Information about code changes"""
    file_path: str
    change_type: str  # 'modified', 'added', 'deleted'
    status: str  # 'committed', 'staged', 'unstaged'
    diff_content: str


@dataclass
class ReviewIssue:
    """Represents a review issue found during analysis"""
    severity: str  # 'critical', 'suggestion', 'positive'
    category: str  # 'security', 'performance', 'style', 'logic', etc.
    description: str
    file_path: str
    line_number: Optional[int]
    suggestion: Optional[str]
    code_snippet: Optional[str]


class PeerReviewWorkflow:
    """Main workflow class for automated peer review"""
    
    def __init__(self, repo_path: str = ".", base_branch: str = None):
        self.repo_path = Path(repo_path).resolve()
        self.base_branch = base_branch or self._detect_base_branch()
        self.current_branch = self._get_current_branch()
        self.changes: List[ChangeInfo] = []
        self.issues: List[ReviewIssue] = []
        self.user_story = ""
        
    def _detect_base_branch(self) -> str:
        """Detect the base branch (main/master)"""
        try:
            # Check for main first, then master
            result = subprocess.run(
                ["git", "rev-parse", "--verify", "main"],
                cwd=self.repo_path,
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                return "main"
        except subprocess.CalledProcessError:
            pass
            
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--verify", "master"],
                cwd=self.repo_path,
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                return "master"
        except subprocess.CalledProcessError:
            pass
            
        return "main"  # Default fallback
    
    def _get_current_branch(self) -> str:
        """Get the current git branch"""
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--abbrev-ref", "HEAD"],
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Failed to get current branch: {e}")
    
    def _run_git_command(self, cmd: List[str]) -> str:
        """Run a git command and return output"""
        try:
            result = subprocess.run(
                cmd,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Git command failed: {' '.join(cmd)}: {e}")
    
    def scan_repository_structure(self) -> Dict:
        """Scan repository structure and identify key files"""
        structure = {
            "root_files": [],
            "directories": [],
            "entry_points": [],
            "config_files": []
        }
        
        for item in self.repo_path.iterdir():
            if item.is_file():
                structure["root_files"].append(item.name)
                if item.name in ["package.json", "requirements.txt", "setup.py", "Cargo.toml", "pom.xml"]:
                    structure["config_files"].append(item.name)
                elif item.name in ["main.py", "index.js", "app.py", "server.py"]:
                    structure["entry_points"].append(item.name)
            elif item.is_dir() and not item.name.startswith('.'):
                structure["directories"].append(item.name)
        
        return structure
    
    def detect_changes(self) -> List[ChangeInfo]:
        """Detect both committed and uncommitted changes"""
        changes = []
        
        # 1. Get committed changes on current branch vs base branch
        committed_changes = self._get_committed_changes()
        changes.extend(committed_changes)
        
        # 2. Get staged changes
        staged_changes = self._get_staged_changes()
        changes.extend(staged_changes)
        
        # 3. Get unstaged changes
        unstaged_changes = self._get_unstaged_changes()
        changes.extend(unstaged_changes)
        
        self.changes = changes
        return changes
    
    def _get_committed_changes(self) -> List[ChangeInfo]:
        """Get committed changes on current branch"""
        changes = []
        
        try:
            # Get diff between base branch and current branch
            diff_output = self._run_git_command([
                "git", "diff", f"{self.base_branch}...{self.current_branch}", "--name-status"
            ])
            
            for line in diff_output.strip().split('\n'):
                if line:
                    parts = line.split('\t')
                    if len(parts) >= 2:
                        status, file_path = parts[0], parts[1]
                        change_type = self._parse_git_status(status)
                        
                        # Get full diff for this file
                        file_diff = self._run_git_command([
                            "git", "diff", f"{self.base_branch}...{self.current_branch}", "--", file_path
                        ])
                        
                        changes.append(ChangeInfo(
                            file_path=file_path,
                            change_type=change_type,
                            status="committed",
                            diff_content=file_diff
                        ))
        except subprocess.CalledProcessError:
            # No committed changes or branch doesn't exist
            pass
        
        return changes
    
    def _get_staged_changes(self) -> List[ChangeInfo]:
        """Get staged changes"""
        changes = []
        
        try:
            # Get staged files
            staged_output = self._run_git_command([
                "git", "diff", "--cached", "--name-status"
            ])
            
            for line in staged_output.strip().split('\n'):
                if line:
                    parts = line.split('\t')
                    if len(parts) >= 2:
                        status, file_path = parts[0], parts[1]
                        change_type = self._parse_git_status(status)
                        
                        # Get staged diff
                        file_diff = self._run_git_command([
                            "git", "diff", "--cached", "--", file_path
                        ])
                        
                        changes.append(ChangeInfo(
                            file_path=file_path,
                            change_type=change_type,
                            status="staged",
                            diff_content=file_diff
                        ))
        except subprocess.CalledProcessError:
            pass
        
        return changes
    
    def _get_unstaged_changes(self) -> List[ChangeInfo]:
        """Get unstaged changes"""
        changes = []
        
        try:
            # Get unstaged files
            unstaged_output = self._run_git_command([
                "git", "diff", "--name-status"
            ])
            
            for line in unstaged_output.strip().split('\n'):
                if line:
                    parts = line.split('\t')
                    if len(parts) >= 2:
                        status, file_path = parts[0], parts[1]
                        change_type = self._parse_git_status(status)
                        
                        # Get unstaged diff
                        file_diff = self._run_git_command([
                            "git", "diff", "--", file_path
                        ])
                        
                        changes.append(ChangeInfo(
                            file_path=file_path,
                            change_type=change_type,
                            status="unstaged",
                            diff_content=file_diff
                        ))
        except subprocess.CalledProcessError:
            pass
        
        return changes
    
    def _parse_git_status(self, status: str) -> str:
        """Parse git status to change type"""
        if status.startswith('A'):
            return 'added'
        elif status.startswith('D'):
            return 'deleted'
        elif status.startswith('M'):
            return 'modified'
        elif status.startswith('R'):
            return 'renamed'
        else:
            return 'modified'
    
    def analyze_code_quality(self) -> List[ReviewIssue]:
        """Perform deep code analysis on changes"""
        issues = []
        
        for change in self.changes:
            if change.change_type == 'deleted':
                continue
                
            file_path = self.repo_path / change.file_path
            if not file_path.exists():
                continue
            
            # Analyze based on file type
            if file_path.suffix in ['.py', '.js', '.ts', '.java', '.cpp', '.c']:
                issues.extend(self._analyze_source_file(change))
            elif file_path.suffix in ['.json', '.yaml', '.yml']:
                issues.extend(self._analyze_config_file(change))
        
        self.issues = issues
        return issues
    
    def _analyze_source_file(self, change: ChangeInfo) -> List[ReviewIssue]:
        """Analyze source code files"""
        issues = []
        file_path = self.repo_path / change.file_path
        
        try:
            content = file_path.read_text(encoding='utf-8')
            lines = content.split('\n')
            
            # Security checks
            issues.extend(self._check_security_vulnerabilities(change, lines))
            
            # Performance checks
            issues.extend(self._check_performance_issues(change, lines))
            
            # Code style checks
            issues.extend(self._check_code_style(change, lines))
            
            # Logic and best practices
            issues.extend(self._check_logic_and_best_practices(change, lines))
            
        except Exception as e:
            issues.append(ReviewIssue(
                severity="suggestion",
                category="analysis",
                description=f"Could not analyze file: {str(e)}",
                file_path=change.file_path,
                line_number=None,
                suggestion=None,
                code_snippet=None
            ))
        
        return issues
    
    def _check_security_vulnerabilities(self, change: ChangeInfo, lines: List[str]) -> List[ReviewIssue]:
        """Check for common security vulnerabilities"""
        issues = []
        
        security_patterns = {
            r'eval\s*\(': "Use of eval() function can be dangerous",
            r'exec\s*\(': "Use of exec() function can be dangerous",
            r'shell=True': "shell=True in subprocess can be vulnerable to injection",
            r'password\s*=\s*["\'][^"\']+["\']': "Hardcoded password detected",
            r'api_key\s*=\s*["\'][^"\']+["\']': "Hardcoded API key detected",
            r'secret\s*=\s*["\'][^"\']+["\']': "Hardcoded secret detected",
        }
        
        for i, line in enumerate(lines, 1):
            for pattern, message in security_patterns.items():
                if re.search(pattern, line, re.IGNORECASE):
                    issues.append(ReviewIssue(
                        severity="critical",
                        category="security",
                        description=message,
                        file_path=change.file_path,
                        line_number=i,
                        suggestion="Consider using environment variables or secure configuration",
                        code_snippet=line.strip()
                    ))
        
        return issues
    
    def _check_performance_issues(self, change: ChangeInfo, lines: List[str]) -> List[ReviewIssue]:
        """Check for performance issues"""
        issues = []
        
        performance_patterns = {
            r'for\s+\w+\s+in\s+.*\.keys\(\)': "Iterating over dict.keys() is inefficient",
            r'for\s+\w+\s+in\s+range\(len\(': "Use enumerate() instead of range(len())",
            r'\.strip\(\)\.split\(\)': "Multiple string operations can be optimized",
            r'list\(.*\.keys\(\)\)': "Creating list from dict.keys() is unnecessary",
        }
        
        for i, line in enumerate(lines, 1):
            for pattern, message in performance_patterns.items():
                if re.search(pattern, line):
                    issues.append(ReviewIssue(
                        severity="suggestion",
                        category="performance",
                        description=message,
                        file_path=change.file_path,
                        line_number=i,
                        suggestion="Optimize this pattern for better performance",
                        code_snippet=line.strip()
                    ))
        
        return issues
    
    def _check_code_style(self, change: ChangeInfo, lines: List[str]) -> List[ReviewIssue]:
        """Check code style and readability"""
        issues = []
        
        # Check line length
        for i, line in enumerate(lines, 1):
            if len(line) > 120:
                issues.append(ReviewIssue(
                    severity="suggestion",
                    category="style",
                    description="Line too long (>120 characters)",
                    file_path=change.file_path,
                    line_number=i,
                    suggestion="Break long lines for better readability",
                    code_snippet=line.strip()
                ))
        
        # Check for TODO/FIXME comments
        for i, line in enumerate(lines, 1):
            if re.search(r'#\s*(TODO|FIXME|HACK)', line, re.IGNORECASE):
                issues.append(ReviewIssue(
                    severity="suggestion",
                    category="maintenance",
                    description="TODO/FIXME comment found",
                    file_path=change.file_path,
                    line_number=i,
                    suggestion="Address this comment or create a ticket",
                    code_snippet=line.strip()
                ))
        
        return issues
    
    def _check_logic_and_best_practices(self, change: ChangeInfo, lines: List[str]) -> List[ReviewIssue]:
        """Check logic and best practices"""
        issues = []
        
        # Check for empty except blocks
        for i, line in enumerate(lines, 1):
            if re.search(r'except\s*:\s*$', line):
                issues.append(ReviewIssue(
                    severity="critical",
                    category="logic",
                    description="Empty except block can hide errors",
                    file_path=change.file_path,
                    line_number=i,
                    suggestion="Add specific exception handling or logging",
                    code_snippet=line.strip()
                ))
        
        # Check for missing return in functions
        for i, line in enumerate(lines, 1):
            if re.search(r'def\s+\w+\s*\([^)]*\)\s*:', line):
                # Simple heuristic - check if function has return statement
                func_lines = lines[i-1:i+10]  # Look ahead 10 lines
                has_return = any('return' in l for l in func_lines if l.strip())
                if not has_return and i < len(lines) - 1:
                    issues.append(ReviewIssue(
                        severity="suggestion",
                        category="logic",
                        description="Function might be missing return statement",
                        file_path=change.file_path,
                        line_number=i,
                        suggestion="Verify if this function should return a value",
                        code_snippet=line.strip()
                    ))
        
        return issues
    
    def _analyze_config_file(self, change: ChangeInfo) -> List[ReviewIssue]:
        """Analyze configuration files"""
        issues = []
        file_path = self.repo_path / change.file_path
        
        try:
            content = file_path.read_text(encoding='utf-8')
            
            # Check for hardcoded secrets in config files
            secret_patterns = [
                r'password["\']?\s*:\s*["\'][^"\']+["\']',
                r'api_key["\']?\s*:\s*["\'][^"\']+["\']',
                r'secret["\']?\s*:\s*["\'][^"\']+["\']',
            ]
            
            lines = content.split('\n')
            for i, line in enumerate(lines, 1):
                for pattern in secret_patterns:
                    if re.search(pattern, line, re.IGNORECASE):
                        issues.append(ReviewIssue(
                            severity="critical",
                            category="security",
                            description="Potential hardcoded secret in config file",
                            file_path=change.file_path,
                            line_number=i,
                            suggestion="Use environment variables or secure configuration management",
                            code_snippet=line.strip()
                        ))
        
        except Exception as e:
            issues.append(ReviewIssue(
                severity="suggestion",
                category="analysis",
                description=f"Could not analyze config file: {str(e)}",
                file_path=change.file_path,
                line_number=None,
                suggestion=None,
                code_snippet=None
            ))
        
        return issues
    
    def generate_review_report(self) -> str:
        """Generate comprehensive peer review report"""
        report = []
        
        # Header
        report.append("# Automated Peer Review Report")
        report.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Branch: {self.current_branch} → {self.base_branch}")
        report.append("")
        
        # Summary
        report.append("## Summary")
        report.append(f"- **Files Changed**: {len(self.changes)}")
        report.append(f"- **Issues Found**: {len(self.issues)}")
        
        critical_issues = [i for i in self.issues if i.severity == "critical"]
        suggestions = [i for i in self.issues if i.severity == "suggestion"]
        
        report.append(f"- **Critical Issues**: {len(critical_issues)}")
        report.append(f"- **Suggestions**: {len(suggestions)}")
        report.append("")
        
        # Changes Overview
        report.append("## Changes Overview")
        for change in self.changes:
            report.append(f"- **{change.file_path}** ({change.change_type}, {change.status})")
        report.append("")
        
        # The Good
        positives = [i for i in self.issues if i.severity == "positive"]
        if positives:
            report.append("## The Good ✅")
            for issue in positives:
                report.append(f"### {issue.category.title()}")
                report.append(f"**File**: `{issue.file_path}`")
                if issue.line_number:
                    report.append(f"**Line**: {issue.line_number}")
                report.append(f"**Description**: {issue.description}")
                if issue.code_snippet:
                    report.append(f"```")
                    report.append(issue.code_snippet)
                    report.append(f"```")
                report.append("")
        
        # Critical Issues
        if critical_issues:
            report.append("## Critical Issues 🚨")
            for issue in critical_issues:
                report.append(f"### {issue.category.title()}")
                report.append(f"**File**: `{issue.file_path}`")
                if issue.line_number:
                    report.append(f"**Line**: {issue.line_number}")
                report.append(f"**Description**: {issue.description}")
                if issue.suggestion:
                    report.append(f"**Suggestion**: {issue.suggestion}")
                if issue.code_snippet:
                    report.append(f"```")
                    report.append(issue.code_snippet)
                    report.append(f"```")
                report.append("")
        
        # Suggestions
        if suggestions:
            report.append("## Suggestions 💡")
            for issue in suggestions:
                report.append(f"### {issue.category.title()}")
                report.append(f"**File**: `{issue.file_path}`")
                if issue.line_number:
                    report.append(f"**Line**: {issue.line_number}")
                report.append(f"**Description**: {issue.description}")
                if issue.suggestion:
                    report.append(f"**Suggestion**: {issue.suggestion}")
                if issue.code_snippet:
                    report.append(f"```")
                    report.append(issue.code_snippet)
                    report.append(f"```")
                report.append("")
        
        # Actionable Diff Section
        if critical_issues or suggestions:
            report.append("## Actionable Diff 🔧")
            report.append("Below are suggested improvements you can apply immediately:")
            report.append("")
            
            for issue in critical_issues + suggestions:
                if issue.code_snippet and issue.suggestion:
                    report.append(f"### Fix for {issue.file_path}:{issue.line_number or 'N/A'}")
                    report.append(f"**Issue**: {issue.description}")
                    report.append(f"**Current Code**:")
                    report.append(f"```")
                    report.append(issue.code_snippet)
                    report.append(f"```")
                    report.append(f"**Suggested Fix**: {issue.suggestion}")
                    report.append("")
        
        return "\n".join(report)
    
    def run_workflow(self, user_story: str = "") -> str:
        """Run the complete peer review workflow"""
        print("🔍 Starting Automated Peer Review Workflow...")
        print(f"Repository: {self.repo_path}")
        print(f"Current Branch: {self.current_branch}")
        print(f"Base Branch: {self.base_branch}")
        print()
        
        # Step 1: Context Initialization
        print("📁 Scanning repository structure...")
        structure = self.scan_repository_structure()
        print(f"Found {len(structure['directories'])} directories and {len(structure['files'])} files")
        
        # Ask for entry point if multiple found
        if len(structure['entry_points']) > 1:
            print("Multiple entry points found:")
            for i, ep in enumerate(structure['entry_points'], 1):
                print(f"{i}. {ep}")
            # In real implementation, would ask user to select
        
        # Step 2: Environment Analysis
        print("\n🌍 Analyzing environment...")
        if not user_story:
            print("Please provide a brief description of the task/user story:")
            print("(In automated mode, you can pass this as a parameter)")
            user_story = input("> ") if sys.stdin.isatty() else "Automated review"
        
        self.user_story = user_story
        print(f"User Story: {user_story}")
        
        # Step 3: Change Detection
        print("\n🔍 Detecting changes...")
        changes = self.detect_changes()
        print(f"Found {len(changes)} changed files:")
        for change in changes:
            print(f"  - {change.file_path} ({change.change_type}, {change.status})")
        
        # Step 4: Deep Code Review
        print("\n🔬 Performing deep code analysis...")
        issues = self.analyze_code_quality()
        print(f"Found {len(issues)} issues:")
        
        critical_count = len([i for i in issues if i.severity == "critical"])
        suggestion_count = len([i for i in issues if i.severity == "suggestion"])
        
        print(f"  - Critical: {critical_count}")
        print(f"  - Suggestions: {suggestion_count}")
        
        # Step 5: Generate Report
        print("\n📝 Generating review report...")
        report = self.generate_review_report()
        
        # Save report to file
        report_file = self.repo_path / "peer_review_report.md"
        report_file.write_text(report, encoding='utf-8')
        print(f"Report saved to: {report_file}")
        
        return report


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Automated Peer Review Workflow")
    parser.add_argument("--repo", default=".", help="Repository path (default: current directory)")
    parser.add_argument("--base-branch", help="Base branch for comparison (default: auto-detect)")
    parser.add_argument("--user-story", help="Brief description of the task being reviewed")
    parser.add_argument("--output", help="Output file for the report (default: peer_review_report.md)")
    
    args = parser.parse_args()
    
    try:
        workflow = PeerReviewWorkflow(args.repo, args.base_branch)
        report = workflow.run_workflow(args.user_story or "")
        
        if args.output:
            output_path = Path(args.output)
            output_path.write_text(report, encoding='utf-8')
            print(f"Report saved to: {output_path}")
        
        print("\n✅ Peer review completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
