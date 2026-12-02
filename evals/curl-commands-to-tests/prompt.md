---
tags: [skill-creator]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

hey, can you write automated tests for these endpoints? I'm learning API testing and these are the calls I've been trying in postman. it's the public jsonplaceholder fake API so it's fine to hit it for real. put everything under a folder named todo-tests and actually run them so I know they pass.

curl https://jsonplaceholder.typicode.com/todos
curl https://jsonplaceholder.typicode.com/todos?userId=3&completed=true
curl https://jsonplaceholder.typicode.com/todos/7
curl -X POST https://jsonplaceholder.typicode.com/todos -H "Content-Type: application/json" -d '{"userId":1,"title":"buy milk","completed":false}'
curl -X PATCH https://jsonplaceholder.typicode.com/todos/7 -H "Content-Type: application/json" -d '{"completed":true}'
curl -X DELETE https://jsonplaceholder.typicode.com/todos/7
