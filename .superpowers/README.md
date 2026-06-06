# Superpowers - Global Installation

Superpowers is a complete software development methodology for your coding AI assistant, built on top of a set of composable skills.

This is a global installation of superpowers skills.

## Included Skills

### Planning & Design
- brainstorming - Socratic design refinement before coding
- writing-plans - Detailed implementation plans
- executing-plans - Batch execution with checkpoints

### Testing
- test-driven-development - RED-GREEN-REFACTOR cycle

### Debugging
- systematic-debugging - 4-phase root cause process
- verification-before-completion - Final validation checklist

### Collaboration & Review
- requesting-code-review - Pre-review checklist
- receiving-code-review - Responding to feedback systematically
- dispatching-parallel-agents - Concurrent subagent workflows
- subagent-driven-development - Fast iteration with two-stage review

### Workflow Management
- using-git-worktrees - Parallel development branches
- finishing-a-development-branch - Merge/PR decision workflow

### Meta
- writing-skills - Skill authoring guide
- using-superpowers - Introduction to the skills system

## How to Use

For each new task, check if a skill applies. If a skill exists for the task type, follow its process. The key skills are:

1. **Brainstorming** - Use before starting any new feature
2. **Writing Plans** - After design, create detailed plan
3. **TDD** - Write tests first, then minimal code
4. **Systematic Debugging** - Find root cause before fixing
5. **Code Review** - Request and receive review properly
6. **Verification** - Always verify before claiming completion

Each skill's SKILL.md contains its complete process.

## Location

Global installation: `~/.superpowers/` (Windows: `%USERPROFILE%\.superpowers\`)
