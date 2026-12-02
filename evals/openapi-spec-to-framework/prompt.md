---
tags: [skill-creator]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

our backend team just gave me the openapi spec for the bookstore service (bookstore-openapi.yaml in this folder). I need a proper automated API test suite for it in python, something our QA team can keep growing and run in github actions. we don't have access to the staging server from here so make sure there's a way to prove the tests themselves work without hitting the real API. Put the whole project in a folder called bookstore-api-tests.

Input files: bookstore-openapi.yaml
