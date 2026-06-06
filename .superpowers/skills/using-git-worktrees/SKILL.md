---
name: using-git-worktrees
description: Use when starting feature work that needs isolation from current workspace or before executing implementation plans
---

# Using Git Worktrees

## Overview

Ensure work happens in an isolated workspace. Prefer your platform's native worktree tools. Fall back to manual git worktrees only when no native tool is available.

**Core principle:** Detect existing isolation first. Then use native tools. Then fall back to git. Never fight the harness.

## Step 0: Detect Existing Isolation

**Before creating anything, check if you are already in an isolated workspace.**

If you are already in a worktree or feature branch — Skip to Step 3 (Project Setup). Do NOT create another worktree.

If you are in a normal repo checkout and the user hasn't indicated a worktree preference, ask for consent before creating a worktree:

> "Would you like me to set up an isolated worktree? It protects your current branch from changes."

## Step 1: Create Isolated Workspace

Prefer native worktree tools if available. If not available, use git worktree.

For local work: Create a worktree on a new feature branch.

## Step 2: Project Setup

Auto-detect and run appropriate setup:
- Node.js: npm install (if package.json exists)
- Python: pip install -r requirements.txt (if needed)
- Go: go mod download (if go.mod exists)

## Step 3: Verify Clean Baseline

Run tests to ensure workspace starts clean.

**If tests fail:** Report failures, ask whether to proceed or investigate.

**If tests pass:** Report ready.

## Quick Reference

| Situation | Action |
|-----------|--------|
| Already in linked worktree | Skip creation |
| Native worktree tool available | Use it |
| No native tool | Git worktree fallback |
| Tests fail during baseline | Report failures + ask |
| No package.json/Cargo.toml | Skip dependency install |

## Common Mistakes

### Fighting the harness
- Problem: Using `git worktree add` when the platform already provides isolation
- Fix: Step 0 detects existing isolation

### Skipping detection
- Problem: Creating a nested worktree inside an existing one
- Fix: Always run Step 0 before creating anything

### Skipping baseline test verification
- Problem: Can't distinguish new bugs from pre-existing issues
- Fix: Report failures, get explicit permission to proceed
