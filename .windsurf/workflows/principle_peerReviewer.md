---
description: Automated Peer Review Workflow for comprehensive code analysis
---

# Automated Peer Review Workflow

This workflow provides a comprehensive, automated peer review process that can be used in any codebase within the Windsurf environment. It performs deep code analysis, checks for best practices, and generates actionable feedback.

## Usage
Run this workflow when you want a thorough peer review of your changes before committing or merging.

## Steps

### 1. Context Initialization
First, we need to understand the repository structure and identify the entry point for analysis.

**Actions:**
- Scan the repository structure to understand the project layout
- Identify the main entry points and key directories
- Ask the user to specify the primary entry point or focus area if needed

### 2. Environment Analysis
Analyze the current git environment and gather context about the changes.

**Actions:**
- Check the current git branch
- Identify the base branch (defaults to main/master, but can be customized)
- Ask the user for a brief description of the task/user story they're working on
- This context helps verify if changes align with the intended functionality

### 3. Change Detection
Extract and analyze the exact changes made in the current branch, including both committed and uncommitted changes.

**Actions:**
- Compare current branch against the base branch for committed changes
- Identify uncommitted changes in the working directory (staged and unstaged)
- Extract the complete diff showing all modifications including:
  - Committed changes on current branch
  - Staged changes ready to commit
  - Unstaged changes in working directory
- Identify all modified, added, and deleted files across all states
- Categorize changes by type (feature, bugfix, refactor, etc.)
- Provide a unified view of all pending changes for comprehensive review

### 4. Deep Code Review
Perform comprehensive analysis of the modified code across multiple dimensions:

#### 4.1 Project Consistency Analysis
- **Architecture Alignment**: Verify changes follow existing architectural patterns
- **Code Style Consistency**: Check adherence to project's coding standards
- **Import Structure**: Ensure imports follow project conventions
- **File Organization**: Validate file and directory structure consistency

#### 4.2 Best Practices Review
- **Clean Code Principles**: Check for readability, maintainability, and simplicity
- **DRY Violations**: Identify code duplication and repetition
- **Security Vulnerabilities**: Scan for common security issues
- **Performance Bottlenecks**: Identify potential performance problems
- **Error Handling**: Verify proper error handling patterns
- **Testing Coverage**: Assess if changes include appropriate tests

#### 4.3 Logic Accuracy Verification
- **Task Alignment**: Verify changes actually implement the described user story
- **Edge Cases**: Check for unhandled edge cases and boundary conditions
- **Business Logic**: Validate business logic correctness
- **Data Flow**: Ensure data flows correctly through the system
- **Integration Points**: Verify proper integration with existing components

### 5. Final Report Generation
Generate a comprehensive peer review report in markdown format with the following sections:

#### 5.1 Summary
- High-level overview of changes
- Scope and impact assessment
- Risk level evaluation
- Overall quality assessment

#### 5.2 The "Good" 
- Positive feedback on well-implemented parts
- Good practices followed
- Clean code examples
- Architectural alignment highlights

#### 5.3 Critical Issues
- Non-negotiable bugs that must be fixed
- Security vulnerabilities
- Performance blockers
- Logic errors that break functionality
- Integration issues

#### 5.4 Suggestions
- Refactoring advice for better code organization
- Nitpicks for improved readability
- Performance optimization opportunities
- Code style improvements
- Best practice recommendations

#### 5.5 Actionable Diff
- Code snippets showing exact improvements
- Before/after comparisons
- Copy-paste ready fixes
- Step-by-step application instructions

## Key Principles

### Be Critical, Not Just Summary
- Don't just describe what the code does
- Look for potential problems and edge cases
- Challenge assumptions and design decisions
- Provide specific, actionable feedback

### Context-Aware Review
- Consider the project's existing patterns and conventions
- Understand the business domain and requirements
- Factor in team expertise and project constraints
- Balance ideal practices with practical considerations

### Actionable Feedback
- Every issue should have a clear solution
- Provide code examples for improvements
- Prioritize issues by severity and impact
- Include step-by-step fix instructions when needed

## Customization Options

### Base Branch Selection
- Default: main or master
- Can be customized to develop, staging, or any other branch
- Useful for feature branch reviews against specific targets

### Review Focus Areas
- Can emphasize security, performance, or maintainability
- Adjustable based on project requirements
- Supports domain-specific review criteria

### Output Format
- Markdown report (default)
- Can be customized for different formats
- Supports integration with various PR systems

## Implementation Notes

This workflow is designed to be:
- **Language Agnostic**: Works with any programming language
- **Framework Independent**: Compatible with any tech stack
- **Project Size Flexible**: Effective for both small and large codebases
- **Integration Ready**: Can be integrated into CI/CD pipelines
- **Change State Comprehensive**: Reviews both committed and uncommitted changes

The workflow leverages Windsurf's built-in capabilities for:
- Repository scanning and analysis
- Git operations and diff extraction (committed, staged, and unstaged)
- Code pattern recognition
- Best practice evaluation
- Automated report generation

## Expected Output

The workflow produces a detailed peer review report that helps developers:
- Identify and fix critical issues before merging
- Improve code quality and maintainability
- Learn from feedback and apply best practices
- Ensure changes align with project standards
- Reduce technical debt and improve long-term sustainability
