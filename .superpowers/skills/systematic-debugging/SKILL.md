---
name: systematic-debugging
description: Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes
---

# Systematic Debugging

## Overview

Random fixes waste time and create new bugs. Quick patches mask underlying issues.

**Core principle:** ALWAYS find root cause before attempting fixes. Symptom fixes are failure.

## The Iron Law

```
NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST
```

If you haven't completed Phase 1, you cannot propose fixes.

## When to Use

Use for ANY technical issue:
- Test failures
- Bugs in production
- Unexpected behavior
- Performance problems
- Build failures
- Integration issues

## The Four Phases

You MUST complete each phase before proceeding to the next.

### Phase 1: Root Cause Investigation

**BEFORE attempting ANY fix:**

1. **Read Error Messages Carefully** - Don't skip past errors or warnings. Read stack traces completely.
2. **Reproduce Consistently** - Can you trigger it reliably? What are the exact steps?
3. **Check Recent Changes** - What changed that could cause this?
4. **Gather Evidence** - Add diagnostic instrumentation to see WHERE it breaks
5. **Trace Data Flow** - Where does bad value originate?

### Phase 2: Pattern Analysis

**Find the pattern before fixing:**
1. Find working examples — locate similar working code in same codebase
2. Compare against references
3. Identify differences — What's different between working and broken?
4. Understand dependencies

### Phase 3: Hypothesis and Testing

**Scientific method:**
1. Form single hypothesis - "I think X is the root cause because Y"
2. Test minimally — Make the SMALLEST possible change to test hypothesis
3. Verify before continuing — Did it work? Yes → Phase 4
4. If you don't know — Say "I don't understand X". Ask for help.

### Phase 4: Implementation

**Fix the root cause, not the symptom:**
1. Create failing test case - Simplest possible reproduction
2. Implement single fix — ONE change at a time. No bundled refactoring.
3. Verify fix — Test passes now? No other tests broken?
4. If ≥3 fixes failed: Question architecture. Discuss with your human partner.

## Red Flags - STOP and Follow Process

If you catch yourself thinking:
- "Quick fix for now, investigate later"
- "Just try changing X and see if it works"
- "Skip the test, I'll manually verify"
- "It's probably X, let me fix that"
- Proposing solutions before tracing data flow

**ALL of these mean: STOP. Return to Phase 1.**

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "Issue is simple, don't need process" | Simple issues have root causes too. Process is fast for simple bugs. |
| "Emergency, no time for process" | Systematic debugging is FASTER than guess-and-check thrashing. |
| "Multiple fixes at once saves time" | Can't isolate what worked. Causes new bugs. |
