---
type: sample_task
priority: normal
created: 2026-01-07
---

# Sample Task: Process This File

This is a sample file to test the AI Employee system.

## Instructions

1. Drop this file in the `Inbox/` folder
2. The File System Watcher will detect it
3. An action file will be created in `Needs_Action/`
4. Run the orchestrator to generate a Claude prompt
5. Claude Code will process the task

## Expected Behavior

When processed, Claude should:
- [ ] Read this file
- [ ] Create a plan in `Plans/`
- [ ] Move this file to `In_Progress/`
- [ ] Complete the task
- [ ] Move to `Done/` when finished

## Test Scenarios

### Scenario 1: Normal Processing
Drop this file in Inbox and run the orchestrator.

### Scenario 2: Priority Detection
Rename this file to include "urgent" and verify priority detection.

### Scenario 3: Approval Flow
Modify the file to request an action requiring approval.

---

*This is a test file - safe to delete after testing*
