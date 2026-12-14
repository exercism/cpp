# F1-0066: Orient — `exercises/practice/phone-number/.docs/introduction.md`

## Explanation

This file gives a short, story-driven introduction to the Exercism C++ `phone-number` practice exercise.
It sets up the real-world scenario of turning messy user-submitted phone numbers into valid, consistently formatted numbers while filtering out unusable ones.
Students starting the exercise read it alongside `.docs/instructions.md`, and Exercism's track tooling (`configlet` and the Exercism platform/CLI) packages and displays it as part of the exercise prompt.
Its main parts are a single `# Introduction` heading followed by three short paragraphs: the LinkLine company context and problem, the learner's mission, and a closing call to action.
Because it is a plain Markdown documentation file rather than C++ source code, there is nothing to compile or run.
Someone can view it rendered on GitHub or the Exercism website, in any Markdown previewer/editor, or directly in the terminal using a command such as `cat` or `nl`.

## Supporting Quotes

- **What is this file for?**
  > `You'll clean up valid numbers, formatting them appropriately for use in the system.` (line 8)
  > `At the same time, you'll identify and filter out any invalid entries.` (line 9)

- **Who or what uses it?**
  > `You've joined LinkLine, a leading communications company working to ensure reliable connections for everyone.` (line 3) — directly addresses the learner beginning the exercise.

- **What are its main parts?**
  > `# Introduction` (line 1) — top-level heading.
  > `The team faces a big challenge: users submit phone numbers in all sorts of formats — dashes, spaces, dots, parentheses, and even prefixes.` (line 4) — paragraph 1 (problem context).
  > `Your mission is to turn this chaos into order.` (line 7) — paragraph 2 (the task/mission).
  > `Are you ready to take on the challenge and keep the connections running smoothly?` (line 12) — paragraph 3 (closing prompt).

- **How would someone run or view it?**
  > `# Introduction` (line 1) — Markdown heading syntax with plain prose paragraphs and no code blocks or build/run commands.

## Commands and Output Used

Command:
```sh
nl -ba exercises/practice/phone-number/.docs/introduction.md
```

Output:
```text
     1	# Introduction
     2	
     3	You've joined LinkLine, a leading communications company working to ensure reliable connections for everyone.
     4	The team faces a big challenge: users submit phone numbers in all sorts of formats — dashes, spaces, dots, parentheses, and even prefixes.
     5	Some numbers are valid, while others are impossible to use.
     6	
     7	Your mission is to turn this chaos into order.
     8	You'll clean up valid numbers, formatting them appropriately for use in the system.
     9	At the same time, you'll identify and filter out any invalid entries.
    10	
    11	The success of LinkLine's operations depends on your ability to separate the useful from the unusable.
    12	Are you ready to take on the challenge and keep the connections running smoothly?
```
