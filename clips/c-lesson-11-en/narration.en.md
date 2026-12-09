# Lesson 11 - Searching for Data in an Array (English narration)

Total runtime: 4.5 min - 38 cues

| # | start | end | narration |
|---|---|---|---|
| 1 | 0.0s | 6.0s | Welcome back! In this lesson we'll learn how to search for data inside an array. |
| 2 | 6.0s | 13.0s | The technique is called linear search: we check the array one element at a time. |
| 3 | 13.0s | 20.0s | When we find the value we're looking for, we store its index and stop with break. |
| 4 | 20.0s | 27.0s | And we use found = -1 to represent the state where nothing has been found yet. |
| 5 | 27.0s | 34.5s | Let's compare two situations: verifying a position we already know, and searching step by step. |
| 6 | 34.5s | 41.5s | If you know the exact position, you can use the index immediately to read the value. |
| 7 | 41.5s | 48.5s | If you don't know the position, you have to scan from the beginning, one element at a time. |
| 8 | 48.5s | 55.5s | When an element equals the target, save the index, then break out of the loop. |
| 9 | 55.5s | 62.5s | Here is the whole algorithm in four steps. Step one: set the target and let found equal -1. |
| 10 | 62.5s | 69.5s | Step two: use a for loop from index zero up to the last element. |
| 11 | 69.5s | 76.5s | Step three: if a[i] equals the target, store i and break. |
| 12 | 76.5s | 84.0s | Step four: after the loop, check whether found is still -1. |
| 13 | 84.0s | 91.0s | Let's look at a real example where the element is found. |
| 14 | 91.0s | 98.0s | Our array a has four elements: 12, 25, 18 and 30. |
| 15 | 98.0s | 105.0s | We set the target to 18 and start with found equal to -1. |
| 16 | 105.0s | 112.0s | Now we run the loop, checking a[i] starting from index zero. |
| 17 | 112.0s | 119.5s | When i equals 2, a[2] is 18, so we save the value and break. |
| 18 | 119.5s | 126.5s | After the loop, found is no longer -1, so we print: Found at 2. |
| 19 | 126.5s | 134.0s | Case one: the value is at the very first position, so found becomes zero and we stop immediately. |
| 20 | 134.0s | 141.5s | Case two: the value is somewhere in the middle, so found becomes 2 and the loop breaks. |
| 21 | 141.5s | 149.0s | Case three: the value is not in the array at all, so found stays at -1. |
| 22 | 149.0s | 156.5s | That's why we must separate found equals zero from not found at all. |
| 23 | 156.5s | 163.5s | Now change the target to 99, a value that doesn't exist in the array. |
| 24 | 163.5s | 170.5s | The loop checks all four elements, but none of them equals 99. |
| 25 | 170.5s | 178.0s | When the loop ends, found is still -1, so the else branch prints: Not found. |
| 26 | 178.0s | 185.0s | Before we finish, here are three common mistakes to avoid. |
| 27 | 185.0s | 192.0s | First: always start found at -1, not at 0, or you'll confuse index zero with not found. |
| 28 | 192.0s | 199.0s | Second: use break so the loop stops at the first match instead of scanning everything. |
| 29 | 199.0s | 206.0s | Third: keep the condition i < n so you never read past the end of the array. |
| 30 | 206.0s | 213.0s | Quick quiz: what does found equal to -1 mean? |
| 31 | 213.0s | 220.0s | A: the value was found at the start. B: the value has not been found yet. |
| 32 | 220.0s | 227.0s | The answer is B, because a real index always starts at zero. |
| 33 | 227.0s | 234.0s | Let's summarise what we covered in this lesson. |
| 34 | 234.0s | 241.0s | Linear search checks elements one by one from the start of the array. |
| 35 | 241.0s | 248.0s | Use found equal to -1 as the starting value before you begin searching. |
| 36 | 248.0s | 255.0s | When you find a match, set found to i, then break out of the loop. |
| 37 | 255.0s | 262.0s | After the loop, check that found is not -1 to confirm the search succeeded. |
| 38 | 262.0s | 270.0s | That's all for lesson eleven. Now open the IDE and try the code yourself. See you next time! |
