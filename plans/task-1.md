# Plan: Call an LLM from Code

## Objective
Create a CLI agent that calls an LLM API and returns a JSON response.

## Requirements
- Read configuration from environment variables: `LLM_API_KEY`, `LLM_API_BASE`, `LLM_MODEL`
- Accept a question as input (command-line argument or stdin)
- Return a JSON response with the LLM's answer
- Include at least one regression test

## Implementation Steps

### 1. Create the agent module (`agent.py`)
- Parse command-line arguments (the question to ask)
- Read environment variables for LLM configuration
- Make an HTTP request to the LLM API
- Parse and return the JSON response

### 2. Document the architecture (`AGENT.md`)
- Explain the agent's purpose
- Describe the component structure
- Document environment variable requirements
- Provide usage examples

### 3. Write tests (`tests/test_agent.py`)
- Test that the agent reads environment variables
- Test the JSON response format
- Test error handling (missing config, API errors)

### 4. Create GitHub workflow
- Create issue: `[Task] Call an LLM from Code`
- Create PR that closes the issue
- Get approval and merge

## Acceptance Criteria
- [ ] `plans/task-1.md` exists with implementation plan
- [ ] `agent.py` exists and works as CLI entry point
- [ ] `AGENT.md` documents the architecture
- [ ] `tests/test_agent.py` has at least 1 passing test
- [ ] Agent reads `LLM_API_KEY`, `LLM_API_BASE`, `LLM_MODEL` from environment
- [ ] GitHub issue created and closed via merged PR
