---
trigger: always_on
description: Expect one single configuration, include no default values for settings, and never fall back to another configuration variable.
---

## No fallbacks

We expect one single configuration. Include no default values for settings, and never fall back to another configuration variable.

- **One setting, one name**: Read each setting from one named variable. Never add an alias, a second name to try, or a built-in value for when it is unset.
- **Unset is an error to show**: When a needed setting is missing, name that variable and stop what needs it. Never guess a value or carry on as if it were set.
- **Never the fix**: When a setting does not reach a surface, propose a fix to how it gets there, never a default or a second variable.
- **Existing ones**: Never copy, extend, or rely on a default or fallback variable you meet. Report it, and remove it as a change of its own.
