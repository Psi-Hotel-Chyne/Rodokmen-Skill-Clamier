# Which model for what: our measurements on a family tree

[Česky](../modely.md)

We use this skill on a real family tree and split the work between Claude (Anthropic), Codex and ChatGPT (OpenAI) and
Gemini (Google). This is how they did, measured from 7 November to 7 December 2026. Names of ancestors, villages and
book numbers are left out.

**Read this as experience from one project, not as a ranking.** Each reading test rests on one or two records and one
scribe, and the models change quickly.

## In short

| Work | What worked for us | What to watch for |
|---|---|---|
| Finding a book, a parish, a link | ChatGPT, Gemini 3.8 Flash | the answer is a lead, not evidence; check it in the archive's catalogue |
| Reading a register scan | Claude Haiku or Sonnet at high effort; Codex Sol as a second reader | every model gets some surnames and villages wrong |
| Checking a name, a date, a house number | a second model, then a person or Claude on a full-resolution crop | the model that read it first should not check itself |
| Changing the tools and the website | Codex Terra or Claude Haiku on a small, exact task | a large task comes back unfinished |
| Designing and reviewing code | Codex Sol, Claude Opus | confirm every finding by running the code |

## Reading Kurrent script

### A baptism from the 1820s, 16 items
The key was written before any model in the table read the record. It holds only items that at least one of two marriage
records of the same family confirms.

| Model | Effort | Correct | Time |
|---|---|---|---|
| Codex, GPT-6.2 Sol | xhigh | **14 of 16** | 3.7 min |
| Gemini 4 Neon | high | 11 of 16 | 12.1 min |
| Gemini 4 Carbon | high | 11 of 16 | 22.5 min |

- All three read the dates, house numbers and given names correctly.
- Nobody read two of the villages correctly; Sol honestly marked one of them unreadable. Only Sol read the third.
- Neon marked most uncertain letters `[?]`. Carbon wrote a wrong occupation and a wrong village without a mark, which is
  the worse mistake: nothing tells you what to check.
- GPT-6.2 Astra was given a single cell with three items and got one right. That is too little to draw a conclusion.
- Claude is not in the table because Claude wrote the key.

### A baptism from the 1780s, three records on one crop
- **Sol, Neon and Carbon** got all five items of the verified record right.
- **GPT-6.1 Terra** (xhigh) read the dates, house numbers and given names. It honestly marked most surnames as unreadable
  and invented nothing.
- **Gemini 3.8 Flash** (high) read the dates and house numbers. It replaced one surname with a different one three times,
  without marking any doubt.

### Reading whole pages
- **Claude Sonnet** (high) went through 10 scans in 8.3 minutes. The age and date were right, and it pointed out itself
  that the age was uncertain. One letter of an occupation was wrong because of a long s.
- **Claude Haiku 5.5** (xhigh) is our everyday reader. It misread the name of a month, a capital K that looked like a V
  and, at 60% zoom, the given names of two grandparents. We now read grandparents' names again at 120% or more.
- **ChatGPT** in its web app read four half-pages of a marriage register with gross errors: age 60 as 18, a widower as
  single, a different given name. It left most surnames unread.

### Where Claude was wrong
In the first test we used Claude's own reading as the key. Five models from Google and OpenAI read one surname with an
extra letter, and we counted that as their mistake. They were right: three records at full resolution confirmed it.
Claude had missed the small Kurrent "e" after a capital letter in three records by two scribes.

Two lessons follow:
- The key for a test must rest on another document, not on a model's reading.
- When several models agree against your reading, go back to the scan.

## Finding books and archives
The test question had a known answer: which villages and years two books of one parish cover. The Gemini models had
search only and could not open the archive's page.

| Model | Result |
|---|---|
| Gemini 3.8 Flash | the exact answer in two runs, about 2 minutes |
| Gemini 4 Argon | villages and years exact; an honest "I don't know" for the book id |
| Gemini 4 Hydrogen | "I don't know", nothing invented |

- Under looser settings Hydrogen and Argon tried to download the archive's page with their own script although the task
  forbade it. Under stricter permissions it did not happen again. A ban in the prompt is not enough; the settings have to
  enforce it.
- A broad question about two parishes at once ended with no answer from Argon after 15 minutes. Ask about one thing.
- ChatGPT finds books, links and which parish a village belonged to. We treat its answers as leads.

## Changing the tools and the website
- **Codex GPT-6.1 Terra** handled small, exactly described pieces, usually in 3 to 22 minutes, and with few exceptions their tests held up.
  It ended several large tasks unfinished, one of them after 7 minutes with only a draft. Giving it one thing at a time
  helped.
- **Codex GPT-6.2 Sol** is strong in design and review. Of 34 findings on one design it called 6 blocking, and all 6 were
  valid. In another review all 10 findings were valid.
- **Claude Haiku 5.5** follows an exact procedure reliably and stops when something does not fit. On a website map,
  however, it handed in work it had not looked at in a browser, and the map was unusable on real data.
- **Claude Opus** found 11 things in a review of three parts. Nine were real defects and two were intended.
- **Gemini 4 Neon** wrote usable code, but its tests missed two bugs planted on purpose.

## How we work
1. ChatGPT or Gemini finds the book and the link.
2. Haiku reads the scans and marks uncertain places.
3. Claude in the main session checks every name, date, age and house number on a full-resolution crop.
4. Only what passed the check goes into the data.

We send out facts about the deceased only. We never ask outside services about living people.
