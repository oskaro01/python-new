Good question! Both are important for improving your Python and DSA problem-solving skills.

## 1. What does “What edge case can break it?” mean?

An **edge case** is an unusual or extreme input that might make your code produce the wrong answer or crash.

For example, suppose you have this function:

```
def find_max(nums):
    return max(nums)
```

Normally:

```
find_max([3, 7, 2, 9])
# Output: 9
```

But what happens with these inputs?

| Input           | What could happen?                 |
| --------------- | ---------------------------------- |
| `[]`            | Crashes because the list is empty  |
| `[5]`           | Only one element — should return 5 |
| `[-8, -2, -10]` | Should return -2, not 0            |
| `[4, 4, 4]`     | All elements are equal             |
| `[1, 2, 2, 3]`  | Contains duplicates                |

The empty list is an edge case that **breaks this particular function**.

When I ask you, "What edge case can break it?", I want you to think:

- What if the input is empty?
- What if there's only one element?
- What if there are duplicates?
- What if all numbers are negative?
- What if the input is very large?

You don't need to test every possibility. Just identify one or two important edge cases and explain what your code would do.

## 2. What does “Write one tiny challenge version without looking” mean?

It means **recreate a small part of the algorithm from memory**, without copying or looking at the original code.

For example, suppose your old file contains:

```
def has_duplicate(nums):
    seen = set()

    for num in nums:
        if num in seen:
            return True
        seen.add(num)

    return False
```

After reviewing and understanding it, I might give you this challenge:

**Your tiny challenge** (Easy)

Write a function `first_duplicate(nums)` that returns the first number encountered for the second time, or `None` if there is no duplicate.

Examples:

```
first_duplicate([2, 5, 3, 5, 2])
# 5

first_duplicate([1, 2, 3])
# None
```

Rules: Don't look at the original code. Try to use a set.

This tests whether you really understand the algorithm rather than just remembering its exact code.

## 3. How we'll follow your daily loop

When you bring your old Python file, we'll work in this order:

1. **Run the file.** You run it and show me the output if needed.
2. **Explain it.** I'll ask you questions one by one. You answer in your own words.
3. **Change one thing.** I'll give you a small modification to implement.
4. **Break the code.** I'll introduce a bug or give you an input that exposes one.
5. **Fix it.** You debug it yourself. I'll give hints only when necessary.
6. **Tiny challenge.** I'll give you a related problem to solve without looking at the original code.
7. **Commit.** Once your code works and you understand it, you commit it to Git.

**One important rule for our practice:** I won't immediately give you solutions. I'll ask questions, review your reasoning, and offer hints so you develop independent problem-solving skills.

Send me your first old Python file whenever you're ready. We'll start with **running it**, then move through the loop one step at a time.