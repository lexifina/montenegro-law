# Montenegro: law history in git

[Crnogorski](README.md) · **English**

<picture>
<source media="(prefers-color-scheme: dark)" srcset="data/effort-dark.svg">
<img alt="Montenegrin law in this repository: what it holds, changes by the year they took effect, completeness against the official sources, and the correctness of what is held" src="data/effort-light.svg" width="880">
</picture>

Part of [lexifina/global-law](https://github.com/lexifina/global-law), one git history for every country's law: this is Montenegro's national law, which global-law reads at `montenegro/national/acts/`.

**Scope**
- The acts the Službeni list Crne Gore (the Official Gazette) publishes and its legal information system (PIS) marks in force: the Constitution with its amendments, laws, Government decrees, regulations, decisions, rules, orders, instructions, plans, programmes, statutes and treaties, national and local, each from its official PDF.
- Tens of thousands of acts, growing as the fetch of the PIS completes; [ACTS.md](ACTS.md) lists every act held, and [data/held.json](data/held.json) every act in force that is not yet held, with the reason.

**Use**
- The PIS shows an act as it was published, and lists the acts that later amended it. Here each act is a folder of article files, so what a provision said, and which act wrote it, is one `git log` or `git blame`.
- Everything can be searched, compared and reused: the texts are official, and our work is public domain (CC0).

## Layout

| Where | What |
| --- | --- |
| `ustav/` | the Constitution (2007), with Amendments I-XVI (2013) and XVII-XXI (2026) applied to the provisions they replace |
| `zakon/`, `uredba/` | laws and Government decrees, by year of publication and PIS id; laws in force from the first publish sit at the top level under their title (`zakon-o-...`, listed in data/paths.json) |
| `odluka/`, `rjesenje/`, `pravilnik/`, `naredba/`, `uputstvo/`, `pravila/`, `poslovnik/`, `statut/`, `program/`, `plan/`, `akt/` | decisions, rulings, regulations, orders, instructions, rules, rules of procedure, statutes, programmes, plans and other acts, national and local |
| `ugovor/` | treaties and other international acts published in the Gazette |
| `ukaz/`, `presuda/` | Presidential decrees (Ukaz) and the Gazette's translations of European Court of Human Rights judgments against Montenegro, which the PIS leaves unclassified (their kind is read from their titles) |
| `local/<unit>/<year>/<id>/` | municipal acts (Službeni list Crne Gore – Opštinski propisi) added from 11 November 2026, by the municipality that issued them (read from each act's own signature block and preamble); earlier municipal acts are still in the kind folders above, listed in data/paths.json |
| `<act>/clan-NNN.md` · `<act>/README.md` | one article per file (one paragraph per line) · the act's versions and notes |
| [ACTS.md](ACTS.md) · `data/` · `tools/` | the act list · tables and indexes · the tools below |

## Questions as git commands

| Question | Command |
| --- | --- |
| What did Article 91 of the Constitution say on 1 January 2020? | `python tools/on.py 2020-01-01 ustav clan-091` |
| Which amendment wrote each paragraph of Article 91? | `git blame ustav/clan-091.md` |
| Every change to an article, word by word | `git log -p --word-diff ustav/clan-127.md` |
| Everything one amendment changed | `git log --author="Amandman XX " --stat` |
| Is an act here current? | `python tools/freshness.py <act id>` |

Read dates with the tools, not `git rev-list --before`: they pick each version by its `In-force:` trailer.

**Or ask in plain words.** The same record is free to use without git, an account or a key:

- **[Ask Claude about Montenegrin law](https://global-law.lexifina.com/v1/try_claude?country=montenegro&q=what%20does%20the%20Labour%20Law%20%28Zakon%20o%20radu%29%20say%20about%20annual%20leave%20%28godi%C5%A1nji%20odmor%29%20today%2C%20and%20how%20has%20its%20%C4%8Dlan%2079%20changed%20since%202020%3F%20Quote%20the%20words%20of%20the%20law%2C%20name%20the%20law%20behind%20each%20change%20with%20the%20day%20it%20took%20effect%2C%20and%20cite%20the%20official%20publisher%27s%20page.)**: one click opens Claude with a first question ready (annual leave in the Labour Law, and how it has changed).
- **[Ask ChatGPT](https://global-law.lexifina.com/v1/try_chatgpt?country=montenegro&q=what%20does%20the%20Labour%20Law%20%28Zakon%20o%20radu%29%20say%20about%20annual%20leave%20%28godi%C5%A1nji%20odmor%29%20today%2C%20and%20how%20has%20its%20%C4%8Dlan%2079%20changed%20since%202020%3F%20Quote%20the%20words%20of%20the%20law%2C%20name%20the%20law%20behind%20each%20change%20with%20the%20day%20it%20took%20effect%2C%20and%20cite%20the%20official%20publisher%27s%20page.)**: the same question in ChatGPT.
- **[Call the API in your browser](https://global-law.lexifina.com/v1/search_law?query=godi%C5%A1nji+odmor&jurisdictions=montenegro)**: Montenegrin law searched for "godišnji odmor", answered as JSON. No key for 5 calls a minute; [every tool](https://global-law.lexifina.com/v1), [keys and documentation](https://lexifina.com/api).

The assistants read it through the free Global law connector (MCP, `https://global-law.lexifina.com/mcp`); the first time, the chat gives the link that adds it. In Claude, choose "Always allow" so that each look-up is not asked about. Ask in Montenegrin or in English.

## Sources

- The Službeni list's legal information system (PIS, [sluzbenilist.me/propisi](https://www.sluzbenilist.me/propisi)): each act's page gives its issue, publication, in-force and application days, its status (Važeći / Nevažeći) and the acts that amend it; `/propisi/<id>/download` gives its PDF, whose text layer is read. Where a PDF's text layer is not its text, the act is read from an alternative text, labelled on its version: the text layer with the characters an old font maps wrongly mapped back (Ĉ→Č, ţ→ž, Ċ→đ, ...; every corrected word checked against the clean texts), or OCR (Tesseract) of scanned pages, gated by word confidence.
- Every version names the official page and PDF it was read from (the `Source:` and `Consolidated:` trailers of its commit, and `portal` in [data/acts.json](data/acts.json)).

## How current is it

Every version names the official page it was read from, so every act can be checked against its source.

<!-- freshness-summary -->
Checked against the official sources: 2026-11-11; 100% of acts verified in the last 7 days, 100% in the last 30 ([data/freshness.json](data/freshness.json)).
<!-- /freshness-summary -->

`python tools/freshness.py <act>` gives an act's status, its last check and the official link. A refresh build script re-reads each act's PIS page within its threshold (7 days for the Constitution, laws and Government decrees, 30 for the rest) and adds new acts as the Gazette publishes them; [data/status.json](data/status.json), rewritten by every run, says whether updates are running and which official sources answered. Statuses and fields are explained in [data/freshness.json](data/freshness.json). Acts in force but not held are in [data/held.json](data/held.json), with the reason; acts published but not yet in force are in [data/pending.json](data/pending.json), and are added on their day.

## Dates, authors and limits

- Each commit is dated at noon, Europe/Podgorica, on the day the change took effect (the PIS "Datum stupanja na snagu", checked against the act's own final article); the author is the act that made it, the committer Lexifina. A separate application day ("Datum početka primjene") is noted on the version.
- Individual and programme acts (appointments, decisions, conclusions, programmes, plans, Presidential decrees, ECHR judgments) whose text states no in-force day and for which the PIS gives none are dated by their publication day in the Službeni list; each such version's note says so. Laws, decrees, rulebooks, statutes and treaties without an in-force day stay held back (data/held.json).
- The PIS publishes no consolidated texts. An act is held as it was published; where the PIS lists later amending acts, the act's status in data/acts.json is `amended, not consolidated` and `amended_by` names those acts, with their official links. Only the Constitution's amendments are applied to its text.
- Where the PIS lists no amending act but later acts' titles name an act as amended or corrected, and no other act in the PIS has its title, it is labelled `amended, not consolidated` too, with those acts as `amended_by`; acts sharing a title stay held back.
- Only the Službeni list Crne Gore is authoritative. The President's promulgation decree printed above a law, and the signatures, are left out; an annex printed after the signature is one unit.
- The 2007 Constitution was published in Cyrillic and its amendments in Latin; each line keeps the script of the text that gave it its words. Nothing is transliterated.
- Every version is read back from git on its in-force day and must match the source; results are in `REPRODUCE.md`.

## Licence

The texts are official texts of Montenegro, which the Law on Copyright and Related Rights (Zakon o autorskom i srodnim pravima) excludes from copyright protection, taken from the Službeni list Crne Gore (www.sluzbenilist.me). Lexifina's arrangement, tables, commit messages and tools are in the public domain (CC0 1.0), as set out in `LICENSE`. This repository is not legal advice and not an official publication.

## More

From [lexifina/global-law](https://github.com/lexifina/global-law):

- [FEATURES.md](https://github.com/lexifina/global-law/blob/main/FEATURES.md): every feature, and what every corpus must support (`git blame`, `law.py`, the MCP tools)
- [FAQ.md](https://github.com/lexifina/global-law/blob/main/FAQ.md): questions and answers · [CONTRIBUTING.md](https://github.com/lexifina/global-law/blob/main/CONTRIBUTING.md): proposing changes · [MCP.md](https://github.com/lexifina/global-law/blob/main/MCP.md): the MCP server · [REPRODUCE.md](https://github.com/lexifina/global-law/blob/main/REPRODUCE.md): how it was built · [CHANGELOG.md](https://github.com/lexifina/global-law/blob/main/CHANGELOG.md)
- [FRESHNESS.md](https://github.com/lexifina/global-law/blob/main/FRESHNESS.md): how current each corpus is · [Monitoring](https://github.com/lexifina/global-law/tree/main/monitoring): whether updates are running · [WATCHING.md](https://github.com/lexifina/global-law/blob/main/WATCHING.md): how each official source is watched for changes
- [performance/](https://github.com/lexifina/global-law/tree/main/performance): how fast the tools are, measured
- [visualisations/](https://github.com/lexifina/global-law/tree/main/visualisations): charts and bridges across the world's law
- [Vulnerabilities](https://github.com/lexifina/global-law/tree/main/vulnerabilities): mistakes in legislation as published
