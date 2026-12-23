# Toolbox

Tools for open-source intelligence, threat intelligence and threat hunting. The app builds its menus and its search from
these files, so this is the only place to add, change or remove a tool.

- [OSINT](osint/README.md): Find and check facts about people, companies, places and websites.
- [Threat intelligence](threat-intelligence/README.md): Find out who is attacking, how they work, and what to do about it.
- [Threat hunting](threat-hunting/README.md): Look for attackers who are already inside your own systems.

Everything is free unless it says (paid tool). Courses and books are kept apart, in [education](../education/README.md).

There are never more than 150 tools, so each one has to earn its place. To add one when the list is full, take out a weaker one.

## Add a tool

Copy a row in the file where the tool belongs. Then run `python scripts/build_readme.py`, which updates the list in the main README,
and run the tests.

```
| **[Name](https://example.org/ "words people might search for")** | free | What it gives you | do one concrete job <!-- domain `https://example.org/?q={q}` --> |
```

- **Access** is `free`, `free account` (you have to sign up) or `(paid tool)`. Use `(paid tool)` when the useful part costs
  money. Never write prices, plans or limits. They change, and people can follow the link.
- **A bold name** means the tool returns a lot of data. Order the rows like this: free and bold, paid and bold, free, paid. The
  tests check it.
- **The words in quotes** help the search find the tool. The app does not show them.
- **Use it to** finishes that sentence with one real situation, in lower case and without a full stop.
- **The hidden comment** lists the kinds of value the tool accepts, using the names in `app/targets.py`, such as `domain, ip`. If
  the tool can open with the value already filled in, add the address after the kind, with `{q}` where the value goes.

Write your own words after trying the tool. Do not copy another person's list. Link to it in
[education](../education/communities-and-collections.md#collections-by-other-people) instead.

`python scripts/check_links.py` tells you which addresses have moved or died.
