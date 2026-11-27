

**One important DSA concept to remember:**

For a list of length `n`, the valid indices are:

                           0 to n-1 

====



## **1. How a dictionary works**

A dictionary stores information in **key-value pairs**.

```
person = {
    "name": "Ayzal",
    "age": 27,
    "city": "Khulna"
}
```

Think of it this way:

| Key      | Value      |
| -------- | ---------- |
| `"name"` | `"Ayzal"`  |
| `"age"`  | `27`       |
| `"city"` | `"Khulna"` |

When you write:

```
print(person["name"])
```

Python:

1. Looks for the key `"name"`.
2. Finds its associated value `"Ayzal"`.
3. Returns `"Ayzal"`.

That's called **key-based lookup**.

## **2. List vs Dictionary**

Here's the important difference:

**LIST**

```
foods = ["rice", "milk", "eggs"]
print(foods[0])
```

Find something using its position.

**DICTIONARY**

```
person = {"name": "Ayzal"}
print(person["name"])
```

Find something using its key.

===

## **3. Your turn: Question 5**



```
student = {
    "name": "Rahim",
    "age": 20,
    "language": "Python"
}
```
What happens if we write:

```
print(student["country"])
```
This produces:

``` 
KeyError: 'country'
```
===


One small correction to your terminology:

You said `"city"` stays as one of the indices.

In a dictionary, we call it a **key**, not an index.

- List → index
- Dictionary → key
- Set → no indexing

Keep those three terms separate!

---

YES! Correct! 

Your code:

```
colors = {"red", "blue", "red", "green"}
```

The set contains:

```
{"red", "blue", "green"}
```

Why?

Because **a set automatically removes duplicate elements.**

Even though `"red"` appears twice in the original data, it is stored only once.

## **Let's remember the three data structures**

| Data structure | Main feature                   |
| -------------- | ------------------------------ |
| List           | Ordered, allows duplicates     |
| Dict           | Key-value pairs                |
| Set            | Unique elements, no duplicates |

## **Question 9: Let's test set membership**

Look at this code:

```
colors = {"red", "blue", "green"}

if "blue" in colors:
    print("blue exists")
```

what does the `in` keyword check here?


## Let's understand `in`

The `in` keyword checks whether an element exists inside a collection.

In your example:

```
colors = {"red", "blue", "green"}

if "blue" in colors:
    print("blue exists")
```

Python asks:

**"Does the value `blue` exist inside `colors`?"**

- Yes → `True`
- No → `False`

Therefore, the `if` condition is satisfied.

### A few more examples

```
# List
foods = ["rice", "milk"]

print("rice" in foods)  # True
print("pizza" in foods) # False

# Set
colors = {"red", "blue"}

print("blue" in colors) # True
```


===


## **Two different jobs:&#x20;**`return`**&#x20;vs&#x20;**`print`

Imagine a function is a little calculator.

```
def add(a, b):
    return a + b
```

When we run:

```
add(5, 3)
```

**The function executes automatically when we call it.**

It calculates `5 + 3` and returns the value `8`. But `return` does not necessarily display anything to us on the screen.

|                  | `return`             | `print()`                    |
| ---------------- | -------------------- | ---------------------------- |
| Job              | Sends a value back   | Displays something on screen |
| Who benefits?    | Other code/functions | Human looking at output      |
| Can we store it? | Yes                  | Not the printed value itself |
| Does it display? | Not by itself        | Yes                          |

## **Let's see the difference**

**Version 1:&#x20;**`return`

```
def add(a, b):
    return a + b

result = add(5, 3)
print(result * 2)
```

Output: 16

Return gives 8 back to the code. We store it in result, then use it to calculate 16.

**Version 2:&#x20;**`print`**&#x20;inside the function**

```
def add(a, b):
    print(a + b)

result = add(5, 3)
print(result)
```

iframe

Output: 8, then None

The function displays 8, but it doesn't return 8. Python automatically gives back None when no return value is provided.

---
**The key idea:**

`return` is for giving the result back to your program so your program can use it. `print()` is for showing something on the screen so a human can see it.
---
You don't need `print()` every time you use `return`. Your code can use returned values behind the scenes in further calculations.

### **Tiny prediction challenge**

Without running this code, what will happen?

```
def add(a, b):
    print(a + b)

x = add(5, 3)

print(x * 2)
```

Will it print 16, print 8 and then something else, or cause an error?

===


Let's walk through the exact code, one line at a time.

```
def add(a, b):
    print(a + b)

x = add(5, 3)

print(x * 2)
```

### Step 1: `add(5, 3)` gets called

The function starts executing.

```
print(a + b)
```

Since `a = 5` and `b = 3`:

**It prints 8 on the screen.**

### Step 2: What goes into `x`?

Here is the important part:

```
x = add(5, 3)
```

The function executes, prints `8`, but it has no `return` statement.

Python therefore automatically returns `None`.

So the assignment is effectively like this:

```
x = None
```

**x does NOT store 8. It stores None.**

### Step 3: What happens at the last line?

```
print(x * 2)
```

Python tries to do:

```
print(None * 2)
```

**This causes a TypeError.**

Python cannot multiply None by 2.

**So the actual result is:**

1. 8 is printed.
2. The program crashes at `x * 2`.

---

## The mental model to keep

**`print(8)`**

Shows 8 to your eyes. Doesn't hand 8 back to the assignment.

**`return 8`**

Hands 8 back to the code. Now a variable can store it, or another calculation can use it.

**executing a function and returning a value are two different things**.

That's a very important Python concept, and you're starting to catch it.

One tiny question to cement it: if we change `print(a + b)` to `return a + b`, what would `x` contain now?



If we change it to `return a + b`:

```
def add(a, b):
    return a + b

x = add(5, 3)
print(x * 2)
```

Here's the flow:

1. `add(5, 3)` executes.
2. `5 + 3` equals `8`.
3. `return 8` hands the value back.
4. `x` stores `8`.
5. `print(x * 2)` calculates `8 * 2`.
6. **It prints 16.**

**x = 8**

The function returned 8, and we stored that value inside x. Then we used x to calculate 16.

You just crossed a genuinely important programming concept: **functions don't merely display results, they can pass results to other parts of a program.**

===

YESSS! :3 Your explanation is correct! You've understood the counting logic. Let's polish your explanation a little, then I'll give you a cheat sheet of the mistakes we encountered so you can revisit it later.

# 🧠 Lesson 1: Important things to remember

## 1. Lists, dictionaries and sets

| Data type  | What it does                       | Example      |
| ---------- | ---------------------------------- | ------------ |
| List       | Stores multiple items, keeps order | `[4, 2, 4]`  |
| Dictionary | Stores key-value pairs             | `{"cat": 3}` |
| Set        | Stores unique items                | `{4, 2, 7}`  |

Remember:

- List indexing starts at `0`.
- Dictionary values are accessed using keys.
- Sets automatically remove duplicates.

## 2. Common mistakes you made

These are worth remembering because they're easy to repeat.

**Mistake 1: Confusing a dictionary with a loop variable**

Incorrect:

```
number = {}
for number in numbers:
```

Correct:

```
number_count = {}
for number in numbers:
```

**Remember:** Give different jobs different variable names.

---

**Mistake 2: Checking the wrong collection**

Incorrect:

```
if number in numbers:
```

Correct:

```
if number in number_count:
```

**Remember:** Ask yourself what you're checking.

- `numbers` = original list.
- `number_count` = dictionary of numbers already counted.
  ---
  **Mistake 3: Using the function name instead of the dictionary**

Incorrect:

```
count_numbers[number] = 1
```

Correct:

```
number_count[number] = 1
```

**Remember:** The function name calls the function. The dictionary variable stores the counts.

---

**Mistake 4: Forgetting `return`**

```
return number_count
```

**Remember:** Return sends the result back to the code that called the function.

---

**Mistake 5: Confusing `print()` and `return`**

- `print()` displays something.
- `return` gives a value back to the caller.

A function without an explicit return value returns `None`.

## 3. The frequency-counting pattern

(Very important pattern)

This is the pattern you just learned:

```
count = {}

for item in items:
    if item in count:
        count[item] = count[item] + 1
    else:
        count[item] = 1

return count
```

Try to understand each line:

| Code                 | Meaning                           |
| -------------------- | --------------------------------- |
| `count = {}`         | Create an empty dictionary        |
| `for item in items:` | Visit each item                   |
| `if item in count:`  | Check if we've counted it before  |
| `count[item] + 1`    | Increase its existing count       |
| `else:`              | It's the first occurrence         |
| `count[item] = 1`    | Start its count at 1              |
| `return count`       | Give back the finished dictionary |

## 4. Why do we add 1?

Your explanation was spot on!

Let's demonstrate:

Suppose our list is:

```
numbers = [4, 4, 4]
```

## Watch the dictionary grow

1. **First 4**

   The key doesn't exist yet.

   `number_count[4] = 1`

   ({4: 1})
2. **Second 4**

   The key already exists!

   `number_count[4] = 1 + 1`

   ({4: 2})
3. **Third 4**

   The key exists again!

   `number_count[4] = 2 + 1`

   ({4: 3})

**Your explanation, polished:**

When a number appears for the first time, we create its dictionary entry with a value of `1`. When that number appears again, we find its existing key and increase its value by `1` instead of resetting it.

Exactly right!

---

## 5. Your personal pre-code checklist

Before writing a frequency-counting function, ask yourself:

- Did I create an empty dictionary?
- Did I give my variables different names?
- Am I looping through the original list?
- Am I checking the dictionary for existing keys?
- Am I increasing existing counts?
- Am I assigning `1` to new keys?
- Did I return the dictionary?
- Did I call the function correctly?

---

OHHH, that's a really good question! 😂 You're noticing that both use `{}`, so you're wondering whether they're the same thing.

**The answer: No!&#x20;**`number_count = {}`**&#x20;creates a dictionary, NOT a set.**

Let's understand why.

## **1. Empty dictionary vs empty set**

Python has a special rule:

```
empty_dict = {}
empty_set = set()
```

| Code    | Data type  |
| ------- | ---------- |
| `{}`    | Dictionary |
| `set()` | Set        |

Python uses `{}` for an empty dictionary by default.

## **2. But what about non-empty curly braces?**

This is where it gets interesting!

**Dictionary**

```
person = {
    "name": "Alex",
    "age": 20
}
```

Key : Value

Stores information using key-value pairs.

**Set**

```
colors = {
    "red",
    "blue",
    "green"
}
```

Unique values

Stores unique elements without key-value pairs.

## **3. Why is&#x20;**`number_count`**&#x20;a dictionary?**

Look at your code:

```
number_count = {}

number_count[4] = 1
number_count[2] = 3
```

The result:

```
{4: 1, 2: 3}
```

Notice the colon `:`?

- `4` is a key.
- `1` is its value.
- `2` is another key.
- `3` is its value.

That's a dictionary!


**Remember this golden rule:**

- `{}` = empty dictionary.
- `set()` = empty set.
- `{1, 2, 3}` = set.
- `{"name": "Alex"}` = dictionary.

