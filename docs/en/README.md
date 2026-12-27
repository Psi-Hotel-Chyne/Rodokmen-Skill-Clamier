<h1 align="center">Rodokmen Clamier</h1>

<p align="center"><a href="../../README.md">Česky</a> · <b>English</b></p>

<p align="center"><b>A family tree from Czech and Slovak parish registers, a family website and a printed book.</b><br>
A skill for Claude Code (experimentally Codex): you know the family, the AI reads the registers.</p>

<p align="center">
  <a href="https://github.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/releases/latest"><img src="https://img.shields.io/github/v/release/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier?label=version" alt="Latest version"></a>
  <a href="https://github.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/actions/workflows/test.yml"><img src="https://github.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/actions/workflows/test.yml/badge.svg" alt="Test status"></a>
  <a href="../../LICENSE"><img src="https://img.shields.io/github/license/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier?label=licence" alt="MIT licence"></a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/python.svg" alt="Python 3.13">
  <img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/node.svg" alt="Node.js 22 / 24">
  <img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/language.svg" alt="Website languages: Czech / English / Slovak">
  <img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/self-hosted.svg" alt="Self-hosted supported">
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/claude.svg" alt="Claude Code supported">
  <img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/codex.svg" alt="Codex supported (experimental)">
  <img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/gemini.svg" alt="Gemini supported (experimental)">
  <a href="https://skills.sh/docs"><img src="https://raw.githubusercontent.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/main/docs/badges/skills.svg" alt="Skills.sh CLI documentation"></a>
</p>

<p align="center"><sub>Codex and Gemini: experimental support. Full compatibility with Gemini CLI has not yet been verified.</sub></p>

<p align="center">
  <img src="../clamier/tmavy.png" width="880" alt="The ancestor fan in the dark theme, from the sample with the invented Novák family">
</p>

You know the family, Claude reads the registers. It finds the records in digitised archives, reads Kurrent script and
Latin, and saves a crop of the original record with a transcript and a translation for every ancestor. From that it
builds a private website with an ancestor fan, family stories, a map of places and memories, and a book for print.

**The skill speaks Czech.** Its guides, messages and the generated book are in Czech, and it works mainly with Czech
and Slovak archives. The family website has a Czech, an English and, if you want it, a Slovak version.

**Origin.** This version joins two skills under the MIT licence and adds its own changes:

- [**Rodokmen**](https://github.com/sarsonj/rodokmen-skill) by **Jindřich Šaršon**: the method, the archive tools and the
  first version of the website. Merged at version 0.13.1.
- [**Po předcích**](https://github.com/lunashirley/rodokmen-matrika) (formerly Rodokmen Matrika, called Matrika here) by **Luna Shirley**, a fork of the skill above:
  the new website, the printed book, richer data and stricter research rules. Merged at version 1.13.1.

This version would not exist without the work of both authors. [NOTICE](../../NOTICE) says who wrote what.

*All pictures come from the sample with the invented Novák family.*

## What this version adds
| New | What it is for |
|---|---|
| **Both versions in one** | the website, book and rules of Matrika together with the archives and databases the original skill gained in 0.13 (Jewish registers, censuses, Arolsen, Mauthausen, holocaust.cz, graves on cintoriny.sk, the Encyclopedia of Brno, a shared memory of parishes and books, Codex) |
| **Contributions on your own server** | relatives send memories, corrections and photos without a Cloudflare account; everything stays on your Linux machine with Node.js |
| **Dark theme** | a button in the header and footer, the default is set in `web.json` |
| **Second tree** | a fan of its own for ancestors outside the direct line: the family of a husband or wife, the other parent of a half-sibling |

| Second tree | A record with clickable words |
|---|---|
| ![Fan of the ancestors of grandfather Bohumil in the light theme](../clamier/druhy-strom.png) | ![Baptism record: clicking the father in the translation shows his name on the register image](../matrika/zapis.png) |

## What you get
- **A family tree you can trust.** Every fact has a source: the register image with the record marked, a transcript and
  a translation. You see at once what is certain, what is probable and what is only a family story.
- **A website the family will read.** The fan, family stories, a map of villages, houses on old maps and memories.
  Every visitor picks who they are, and the website then writes "your great-grandfather".
- **A book that stays in the family.** A PDF for print and ring binding.
- **The family can take part.** The **Doplnit** (Add) button sends a memory, a correction, a new record or a photo; Claude shows you each one and adds it only after you say yes.
- **You need no genealogy or programming.** Claude asks only what you know and does the technical work.

## How it goes
| Phase | What you do | What Claude does |
|---|---|---|
| 0. Preparation | approve the installation of programs | sets up the project |
| 1. Interview | tell the story, add documents and photos, ask relatives | writes it down, reads the documents, prepares questions |
| 2. Registers | decide the disputed points | searches from the youngest to the oldest, makes crops, transcripts and translations |
| 3. Stories | add anecdotes, approve the texts | writes family stories, looks up houses, villages and crafts |
| 4. Website | look at it and say what to change | builds it and shows a preview on your computer |
| 5. Publishing | create an account (Cloudflare is free) or give your own server, approve the content | deploys the website behind a family question |
| 6. Book (optional) | say who it is for | builds a PDF on your computer |

Count on several evenings and a paid Claude plan. Czech registers are online only up to a certain date: births older than
100 years, marriages and deaths older than 75 years. Claude tells you when a registry office has to be asked.

## Getting started
1. Install the skill (below) and restart Claude Code.
2. Write "chci začít rodokmen" (I want to start a family tree) or `/rodokmen`.
3. Ask for the sample first. Claude sets up the invented Novák family and starts its website within minutes.
4. Next time open Claude Code right in the project folder. It reads where you stopped and goes on.

**Claude Code:**
```
/plugin marketplace add Psi-Hotel-Chyne/Rodokmen-Skill-Clamier
/plugin install rodokmen@rodokmen-clamier
```
**Codex (experimental):**
```
codex plugin marketplace add Psi-Hotel-Chyne/Rodokmen-Skill-Clamier
codex plugin add rodokmen@rodokmen-clamier
```
Codex blocks the internet by default, so the skill asks whether to allow it for the project folder. The network guard
does not work there.

**By hand:** download the repository (**Code → Download ZIP**) and copy the folder `skills/rodokmen` to `~/.claude/skills/`
(Windows `C:\Users\<name>\.claude\skills\`).

Switch off the original skill and Matrika if you have them. All three are called `rodokmen` and would clash.

### Updates
| Installed as | What to run |
|---|---|
| Claude Code plugin | `claude plugin marketplace update rodokmen-clamier` and `claude plugin update rodokmen@rodokmen-clamier` |
| Codex plugin | `codex plugin marketplace upgrade rodokmen-clamier` |
| by hand | download the new version and replace the folder |

Restart the application afterwards. Claude says when a new version is out and offers to update a running project; your
data and your own changes stay.

### Moving from the original skill or Matrika
The data format is the same. Switch the old skill off, install this one and open Claude Code in the project folder. Back
the project up first (a git commit is enough). Moving from the original skill replaces the website with the new one; if
you changed the old one yourself, tell Claude beforehand.

**Current version: 2.0.10 (27 December 2026).** Changes by version are in [CHANGELOG.md](../../CHANGELOG.md) (Czech).

## Three versions side by side
| Area | Original skill 0.13.1 | Matrika 1.12.5 | This version |
|---|---|---|---|
| Archives and databases | the widest set | without the news of 0.13 | all of both |
| Proven ancestor | read on the image, two signs in the method | two independent signs are a condition, the link to the parents is graded too | as Matrika |
| Failed search | in the diary with its range | also a label on every search and nine checks | as Matrika |
| Memory of parishes and books across projects | yes | no | yes |
| Extra data (memories, houses, timeline, context) | no | yes | yes |
| Website | one front page and subpages | five parts, "Who are you?", English and Slovak | as Matrika, plus the dark theme and the second tree |
| Contributions and family link | no | Cloudflare | Cloudflare and your own server with Node.js |
| Printed book | no | yes | yes |
| Living people | rules in the guide, protection in the GEDCOM export | also checked by the data check and the website build | as Matrika |
| Codex | experimental | experimental, also Antigravity | experimental, also Antigravity |

## Where the website can run
| `hosting` | Where | Contributions and family link |
|---|---|---|
| `cloudflare` (default) | Cloudflare, free, `npm run nasadit-cloudflare` | yes |
| `node` | your own Linux with Node.js behind nginx, `npm run nasadit-server` | yes, the data stays on your server |
| `netlify` | Netlify | no |
| `server` | Docker or CapRover | no |
| `apache` | ordinary Apache hosting | no |

The website is behind the family question everywhere. Your own server is described (in Czech) in
[RUNBOOK.md](../../skills/rodokmen/template/web/RUNBOOK.md).

## What is in the repository
| Path | What is there |
|---|---|
| `skills/rodokmen/SKILL.md` | the main guide for Claude |
| `skills/rodokmen/reference/` | detailed guides: reading registers, archives, method, data, website, book, privacy |
| `skills/rodokmen/tools/` | Python tools: archives, crops, data checks, website export, GEDCOM, book |
| `skills/rodokmen/template/web/` | the family website (Astro), its login gate and deployment |
| `skills/rodokmen/template/ukazka/` | the invented Novák family to try everything on |
| `docs/` | settings, this page, pictures |
| `tests/` | tests: `python -I -X utf8 tests/run_all.py` |

Your family tree lives in its own project folder, not in this repository.

## What you need
- **Claude Code** and a paid Claude plan, experimentally Codex. The Pro plan is probably enough only for a trial; count on
  the lowest Max plan for a whole tree.
- **macOS or Windows** (Windows 10 is enough). Linux should work.
- **Python 3, Node.js 22.23.4 or newer, ImageMagick and git.** Claude checks what is missing and helps to install it.
- **A browser for Claude** for the archives that refuse download tools: the Playwright plugin, for Prague and Opava
  [Claude in Chrome](https://claude.com/chrome).
- **For the book:** Chrome or Edge and `pdftotext`.
- **To publish the website:** a free Cloudflare account, or your own Linux server with Node.js 22 and nginx.

The author of the original skill recommends **Claude Opus 5.6** as the main model with **Claude Sonnet 5.6** as helpers, and
**GPT-6.3-Astra** in Codex. A weaker model makes more mistakes in old handwriting.

How Claude, Codex and Gemini models did on our family tree, in reading Kurrent, finding books and changing the tools, is in
[models.md](models.md).

For searching we steadily use **Google, Codex and Claude**. What they find is a lead; only what was read on the register
image goes into the tree.

## Privacy
The project holds personal data of your family and stays on your computer. The website is behind a family question and is
not indexed; without the question the tool does not deploy it. It protects against chance visitors, it is not a safe:
whoever knows the answer sees everything on the website. Living relatives have only a name, a year of birth and their
links in the data. If you back the project up to GitHub, use a **private** repository.

Community sharing is optional. Claude asks **once** whether it may share what it read itself: orientation points in books
and transcripts of records older than 100 years (births) and 75 years (marriages, deaths). Crops, photos, family data and
the conclusions of the tree are not shared. Details in Czech: [sdileni.md](../../skills/rodokmen/reference/sdileni.md).

## Security
- **No code runs by itself.** The plugin has no hooks and no MCP servers. The optional network guard is a hook of your
  project and Claude asks before switching it on.
- **A brake against being blocked.** All tools share one limit per archive and stop after a warning from it.
- **Where the scripts write:** the project folder, a cache of images, the state of the brake, `~/.rodokmen_sdilene`
  (parishes, books and your consents), npm and the login of the deployment tool.
- **Which servers they contact:** the archives and databases, map services, `api.github.com` (is there a new version?),
  the npm registry, and the hosting only when you publish the website.
- Keep command approval on in Claude Code, and install skills only from people you trust.

Report a vulnerability privately, see [SECURITY.md](../../SECURITY.md).

## Limits
- **It is an aid, not a genealogist.** AI misreads names and mixes up two men called Jan from one village. That is why every
  fact has a source and you decide the disputed points.
- Your own server was tried with the sample on Debian 13 behind nginx, but not the upload over ssh or a longer run. According to the Matrika README the
  Cloudflare deployment with the new gate had no live test on a real account either.
- Old maps cover only Czechia.
- There is one second tree. The website cannot show more fans outside the direct line.

## Feedback
[Issues of this repository](https://github.com/Psi-Hotel-Chyne/Rodokmen-Skill-Clamier/issues), in Czech or English. Issues
are public: write nothing about living people and no answer to a family question. See also
[CONTRIBUTING.md](../../CONTRIBUTING.md).

## Licence
[MIT](../../LICENSE). Use, change and share the skill freely, and keep the names of the authors. Jindřich Šaršon wrote the
original skill, Luna Shirley wrote Matrika, and [NOTICE](../../NOTICE) names the authors of other parts.
