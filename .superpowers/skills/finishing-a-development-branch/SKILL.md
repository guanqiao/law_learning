---
name: finishing-a-development-branch
description: Use when implementation is complete, all tests pass, and you need to decide how to integrate the work
---

# Finishing a Development Branch

## Overview

Guide completion of development work by presenting clear options and handling chosen workflow.

**Core principle:** Verify tests → Detect environment → Present options → Execute choice → Clean up.

**Announce at start:** "I'm using the finishing-a-development-branch skill to complete this work."

## The Process

### Step 1: Verify Tests

**Before presenting options, verify tests pass:**

Run the project's test suite.

**If tests fail:**
```
Tests failing. Must fix before completing.

Cannot proceed with merge/PR until tests pass.
```

Stop. Don't proceed to Step 2.

**If tests pass:** Continue to Step 2.

### Step 2: Present Options

**Present exactly these options:**

```
Implementation complete. What would you like to do?

1. Merge back to base branch locally
2. Push and create a Pull Request
3. Keep the branch as-is (I'll handle it later)
4. Discard this work

Which option?
```

### Step 3: Execute Choice

#### Option 1: Merge Locally
Merge to base branch, verify tests on merged result, delete branch.

#### Option 2: Push and Create PR
Push branch, create PR with summary and test plan. Do NOT clean up — user needs it alive to iterate on PR feedback.

#### Option 3: Keep As-Is
Report branch name. Don't cleanup.

#### Option 4: Discard
Confirm first. If confirmed, delete branch.

## Common Mistakes

**Skipping test verification**
- Problem: Merge broken code, create failing PR
- Fix: Always verify tests before offering options

**Open-ended questions**
- Problem: "What should I do next?" is ambiguous
- Fix: Present exactly 4 structured options

**No confirmation for discard**
- Problem: Accidentally delete work
- Fix: Require typed confirmation

## Red Flags

**Never:**
- Proceed with failing tests
- Merge without verifying tests on result
- Delete work without confirmation
- Force-push without explicit request

**Always:**
- Verify tests before offering options
- Present exactly 4 options
- Get confirmation for discard
