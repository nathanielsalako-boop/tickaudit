# Contributing to TickAudit

For a bug report, include your Python version, command, expected exit status and a small synthetic CSV that reproduces the problem. Replace real sensor values, machine names and paths with invented examples.

For a change, fork the repository, create a branch and add a regression test in `test_tickaudit.py`. Run `python3 -B -m unittest -v` and the README example. The example should exit with status 1.

Keep file processing streaming and preserve integer precision. Explain changes to JSON fields, line numbers or exit codes in your pull request so users can update their scripts.

A good first contribution is a test covering quoted, multiline CSV records and the physical line number reported after one.
