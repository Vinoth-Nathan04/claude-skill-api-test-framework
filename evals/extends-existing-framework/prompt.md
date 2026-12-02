---
tags: [skill-creator]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

This folder is our existing API test project (pytest). Please add test coverage for the /comments resource of jsonplaceholder: listing, filtering by postId, getting one comment, and the error cases. Run the whole suite at the end.

Input files: helpers/http.py, helpers/__init__.py, tests/conftest.py, tests/test_users.py, pytest.ini
