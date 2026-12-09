from pathlib import Path
import json

cues = [
 (0.0, 6.0, "Welcome back! In this lesson we'll learn how to search for data inside an array."),
 (6.0, 13.0, "The technique is called linear search: we check the array one element at a time."),
 (13.0, 20.0, "When we find the value we're looking for, we store its index and stop with break."),
 (20.0, 27.0, "And we use found = -1 to represent the state where nothing has been found yet."),
 (27.0, 34.5, "Let's compare two situations: verifying a position we already know, and searching step by step."),
 (34.5, 41.5, "If you know the exact position, you can use the index immediately to read the value."),
 (41.5, 48.5, "If you don't know the position, you have to scan from the beginning, one element at a time."),
 (48.5, 55.5, "When an element equals the target, save the index, then break out of the loop."),
 (55.5, 62.5, "Here is the whole algorithm in four steps. Step one: set the target and let found equal -1."),
 (62.5, 69.5, "Step two: use a for loop from index zero up to the last element."),
 (69.5, 76.5, "Step three: if a[i] equals the target, store i and break."),
 (76.5, 84.0, "Step four: after the loop, check whether found is still -1."),
 (84.0, 91.0, "Let's look at a real example where the element is found."),
 (91.0, 98.0, "Our array a has four elements: 12, 25, 18 and 30."),
 (98.0, 105.0, "We set the target to 18 and start with found equal to -1."),
 (105.0, 112.0, "Now we run the loop, checking a[i] starting from index zero."),
 (112.0, 119.5, "When i equals 2, a[2] is 18, so we save the value and break."),
 (119.5, 126.5, "After the loop, found is no longer -1, so we print: Found at 2."),
 (126.5, 134.0, "Case one: the value is at the very first position, so found becomes zero and we stop immediately."),
 (134.0, 141.5, "Case two: the value is somewhere in the middle, so found becomes 2 and the loop breaks."),
 (141.5, 149.0, "Case three: the value is not in the array at all, so found stays at -1."),
 (149.0, 156.5, "That's why we must separate found equals zero from not found at all."),
 (156.5, 163.5, "Now change the target to 99, a value that doesn't exist in the array."),
 (163.5, 170.5, "The loop checks all four elements, but none of them equals 99."),
 (170.5, 178.0, "When the loop ends, found is still -1, so the else branch prints: Not found."),
 (178.0, 185.0, "Before we finish, here are three common mistakes to avoid."),
 (185.0, 192.0, "First: always start found at -1, not at 0, or you'll confuse index zero with not found."),
 (192.0, 199.0, "Second: use break so the loop stops at the first match instead of scanning everything."),
 (199.0, 206.0, "Third: keep the condition i < n so you never read past the end of the array."),
 (206.0, 213.0, "Quick quiz: what does found equal to -1 mean?"),
 (213.0, 220.0, "A: the value was found at the start. B: the value has not been found yet."),
 (220.0, 227.0, "The answer is B, because a real index always starts at zero."),
 (227.0, 234.0, "Let's summarise what we covered in this lesson."),
 (234.0, 241.0, "Linear search checks elements one by one from the start of the array."),
 (241.0, 248.0, "Use found equal to -1 as the starting value before you begin searching."),
 (248.0, 255.0, "When you find a match, set found to i, then break out of the loop."),
 (255.0, 262.0, "After the loop, check that found is not -1 to confirm the search succeeded."),
 (262.0, 270.0, "That's all for lesson eleven. Now open the IDE and try the code yourself. See you next time!"),
]

def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return "%02d:%02d:%05.2f" % (h, m, s)

base = Path("/home/user/kuroya/clips/c-lesson-11-en")
lines = []
for i, (a, b, txt) in enumerate(cues, 1):
    lines += [str(i), ts(a).replace(".", ",") + " --> " + ts(b).replace(".", ","), txt, ""]
(base / "lesson11.en.srt").write_text("\n".join(lines), encoding="utf-8")

md = ["# Lesson 11 - Searching for Data in an Array (English narration)", "",
      "Total runtime: %.1f min - %d cues" % (cues[-1][1] / 60, len(cues)), "",
      "| # | start | end | narration |", "|---|---|---|---|"]
for i, (a, b, txt) in enumerate(cues, 1):
    md.append("| %d | %.1fs | %.1fs | %s |" % (i, a, b, txt))
(base / "narration.en.md").write_text("\n".join(md) + "\n", encoding="utf-8")
(base / "cues.json").write_text(json.dumps(
    [{"i": i, "start": a, "end": b, "text": t} for i, (a, b, t) in enumerate(cues, 1)],
    ensure_ascii=False, indent=1), encoding="utf-8")
print("cues:", len(cues), "runtime:", cues[-1][1], "s")
