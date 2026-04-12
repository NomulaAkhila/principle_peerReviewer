---
description: Smart Review Workflow for both self-review and external PR analysis
---

# Smart Review Workflow

This workflow provides comprehensive automated review for both self-review (local changes) and external PR analysis. It performs efficient, targeted code analysis with optimized performance and minimal complexity.

## Usage
- **Self Review**: Run this workflow before committing/merging your local changes
- **External PR Review**: Run this workflow to review external pull requests from any repository

## Steps

### 1. Review Mode Selection
Quickly determine the review type to optimize the analysis approach.

**Actions:**
- Ask: "Are you reviewing your own changes (self-review) or an external PR?"
- **Self Review**: Analyze local git changes (committed + staged + unstaged)
- **External PR**: Clone/fetch the PR and analyze the diff
- Set performance parameters based on review type

### 2. Targeted Context Analysis
Gather only essential context for efficient analysis.

**Actions:**
- **Self Review**: Get current branch vs base branch diff
- **External PR**: Get PR diff from remote repository
- Identify changed files (max 50 files for performance)
- Get brief task description from user
- Skip full repository scan - focus only on changed files

### 3. Optimized Change Detection
Extract only the relevant changes for review.

**Actions:**
- Get unified diff of changes (limit to 10,000 lines for performance)
- Identify file types and prioritize critical files (config, main logic, tests)
- Filter out auto-generated files, dependencies, and documentation changes
- Categorize changes: Critical, Important, Minor
- Focus analysis on Critical and Important files first

### 4. Focused Code Analysis
Perform efficient, targeted analysis based on change priority.

#### 4.1 Critical Files Analysis (High Priority)
- **Security Issues**: Scan for vulnerabilities, authentication flaws, data exposure
- **Logic Errors**: Check for null pointer exceptions, race conditions, infinite loops
- **Performance Issues**: Identify bottlenecks, memory leaks, inefficient algorithms
- **Breaking Changes**: API changes, database schema changes, configuration changes

#### 4.2 Important Files Analysis (Medium Priority)
- **Code Quality**: Check readability, maintainability, and adherence to standards
- **Error Handling**: Verify proper exception handling and error messages
- **Testing**: Assess test coverage and test quality for changed functionality
- **Integration**: Check compatibility with existing systems and APIs

#### 4.3 Minor Files Analysis (Low Priority)
- **Code Style**: Check formatting, naming conventions, and documentation
- **Optimization**: Suggest minor performance improvements and refactoring opportunities
- **Best Practices**: Recommend better patterns and approaches

### 5. Streamlined Report Generation
Generate a concise, actionable report focused on the most important findings.

#### 5.1 Executive Summary
- **Change Overview**: Brief description of what changed
- **Risk Assessment**: High/Medium/Low risk with reasoning
- **Recommendation**: Approve/Request Changes/Major Concerns
- **Files Changed**: Total count and breakdown by type

#### 5.2 Critical Issues (Must Fix)
- **Security**: Vulnerabilities and exposure risks
- **Logic**: Bugs and breaking changes
- **Performance**: Major bottlenecks and resource issues
- **Integration**: Compatibility and API conflicts

#### 5.3 Important Suggestions (Should Fix)
- **Code Quality**: Maintainability and readability improvements
- **Error Handling**: Missing exception handling and edge cases
- **Testing**: Gaps in test coverage and test quality
- **Best Practices**: Better patterns and approaches

#### 5.4 Quick Wins (Nice to Have)
- **Style**: Formatting and naming conventions
- **Optimization**: Minor performance improvements
- **Documentation**: Missing or unclear comments

#### 5.5 Action Items
- **Priority List**: Numbered list of fixes in order of importance
- **Code Examples**: Copy-paste ready solutions for critical issues
- **Files to Review**: Specific files and line numbers to check

## Performance Optimizations

### Speed First Approach
- **Limited Scope**: Analyze only changed files (max 50 files)
- **Prioritized Analysis**: Critical files first, then important, then minor
- **Diff Limits**: Cap analysis at 10,000 lines of changes
- **Smart Filtering**: Skip auto-generated files, dependencies, docs

### Memory Efficiency
- **Stream Processing**: Process files in chunks, not all at once
- **Cached Results**: Reuse analysis results for similar patterns
- **Selective Deep Dive**: Full analysis only for high-priority files

## Key Principles

### Action-First Review
- Focus on what needs to be fixed, not just what was changed
- Prioritize security, logic errors, and breaking changes
- Provide clear, copy-paste ready solutions
- Order feedback by impact and urgency

### Smart Context
- Adapt analysis based on file type and change complexity
- Consider project patterns without full repository scans
- Balance thoroughness with performance constraints

### Pragmatic Feedback
- Every issue has a clear solution or workaround
- Code examples for critical and important issues
- Prioritized action items for immediate implementation

## Mode-Specific Features

### Self Review Mode
- **Local Git Integration**: Analyze committed, staged, and unstaged changes
- **Branch Comparison**: Compare against base branch (main/master/develop)
- **Progressive Analysis**: Start with uncommitted changes, then branch diff

### External PR Mode
- **Remote Integration**: Fetch PR diff from GitHub/GitLab/Bitbucket
- **Context Cloning**: Minimal clone for PR analysis
- **Cross-Repository**: Works with any public or accessible repository
- **Interactive Review**: Post comments, approve/reject PRs directly
- **Inline Comments**: Add specific line-by-line feedback
- **GitHub Integration**: Use GitHub API for PR interactions

## Quick Start Commands

### Self Review
```
/smart_review
Answer: "self-review"
Provide task description when prompted
```

### External PR Review
```
/smart_review
Answer: "external-pr"
Provide: Repository URL and PR Number (e.g., "owner/repo" and "123")
```

## External PR Review Process

### Step 1: PR Input
- **Repository**: `owner/repo` format (e.g., "microsoft/vscode")
- **PR Number**: Numeric PR ID (e.g., "1234")
- **Authentication**: GitHub token for private repos or posting comments

### Step 2: Analysis & Summary
- **Fetch PR Data**: Get diff, files changed, and PR metadata
- **Generate Review**: Create comprehensive analysis report
- **Risk Assessment**: High/Medium/Low risk evaluation
- **Recommendation**: Approve/Request Changes/Needs Work

### Step 3: Interactive Actions
After review summary, user chooses from:

#### **Option A: Post Review Comments**
- **General Comment**: Post overall review as PR comment
- **Inline Comments**: Post specific line-by-line suggestions
- **Critical Issues**: High-priority feedback on problematic code
- **Suggestions**: Improvement recommendations

#### **Option B: Approve PR**
- **Approve**: Mark PR as approved with review summary
- **Approve with Suggestions**: Approve but leave improvement suggestions
- **Conditional Approval**: Approve pending minor fixes

#### **Option C: Request Changes**
- **Request Changes**: Mark PR as "needs work" with detailed feedback
- **Block Merge**: Prevent merge until critical issues are fixed

#### **Option D: Skip Actions**
- **Review Only**: Get analysis without posting anything
- **Save Draft**: Save review for later posting

### Step 4: Confirmation
- **Preview**: Show exactly what will be posted before submission
- **Confirm**: User confirms before any GitHub API calls
- **Results**: Show success/failure of posted actions

## GitHub API Integration

### Authentication Required
- **GitHub Token**: Personal Access Token with `repo:status` and `public_repo` scopes
- **Setup**: Create token at https://github.com/settings/tokens
- **Security**: Token stored securely, used only for API calls

### API Actions Available
- **POST Comments**: Add review comments to PR
- **POST Inline Comments**: Add line-specific feedback
- **Approve PR**: Mark PR as approved
- **Request Changes**: Set PR status to "needs work"
- **Get PR Data**: Fetch diff, metadata, and discussion

### Rate Limits
- **GitHub Limits**: 5,000 requests/hour for authenticated users
- **Optimized Usage**: Minimal API calls, batch operations
- **Error Handling**: Graceful handling of rate limits and permissions

## Expected Output

The workflow produces a concise, actionable review report that:
- **Identifies Critical Issues**: Security, logic, and breaking changes
- **Prioritizes Fixes**: Numbered action items by importance
- **Provides Solutions**: Copy-paste ready code examples
- **Saves Time**: Focused analysis on what matters most
- **Enables Quick Decisions**: Clear approve/request changes recommendation
