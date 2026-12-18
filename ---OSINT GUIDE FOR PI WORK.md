# OSINT for Private Investigators: A Practical Field Guide

**Audience:** Private Investigators new to digital research  
**Goal:** Take you from zero to confidently using core OSINT tools in real investigations  
**Version:** 1.0

---

<div class="copyright-page">

**OSINT for Private Investigators: A Practical Field Guide**

Copyright © 2026 Dennis Keefe. All rights reserved.

This guide is licensed for **personal use only**. No part of this publication may be reproduced, redistributed, or resold in any form without the prior written permission of the author. If you received this file from a source other than Gumroad or the author directly, you may have an unauthorized copy.

*Version 1.0 — First Edition*

</div>

---

## Table of Contents

1. What Is OSINT?
2. Legal and Ethical Foundations
3. Setting Up Your Workspace
4. Tool Deep Dives
   - `Hunter.io`
   - `Whoxy`
   - `Epieos`
   - `HaveIBeenPwned`
   - `DeHashed`
   - `DNS Dumpster`
   - `Shodan`
   - `VisualPing`
   - `Wigle`
   - `Clustrmaps`
   - `PACER`
   - `Carnet.ai`
5. Social Media Intelligence (SOCMINT)
6. Investigation Workflows
7. Analytical Methodology
8. Behavioral and Contextual Analysis
9. Evidence Preservation
10. Common Mistakes
11. Cheat Sheet Appendix
12. Glossary
13. Next Steps

---

## Chapter 1: What Is OSINT?

**OSINT** stands for **Open Source Intelligence**. "Open source" here does not mean software — it means *publicly available*. OSINT is the discipline of collecting, analyzing, and connecting information that anyone can legally access: court records, business registrations, social media, domain registrations, data breaches, network infrastructure, and more.

For a private investigator, OSINT is **digital legwork**. The instincts you already have — following a paper trail, spotting inconsistencies in a story, finding someone who doesn't want to be found — translate directly to the digital world. The difference is scale and speed. A search that would have taken a week of phone calls and courthouse visits in 2005 can now take thirty minutes.

### The OSINT Mindset

Effective OSINT investigators share a few habits that separate productive searches from wasted time:

**Start with what you know.** Every investigation begins with at least one data point: a name, a phone number, an email address, a business name, a vehicle. Your job is to use that seed data to generate new data points, then follow those threads.

**Think in pivots.** A pivot is when you take something you found and use it as the starting point for the next search. An email leads to a username. A username leads to a forum account. A forum account reveals a city. A city plus a name leads to a court record. Each tool in this guide produces outputs that become inputs for the next tool.

**Corroborate everything.** A single result from a single tool is a lead, not a fact. Two independent sources pointing to the same conclusion are evidence. Three are something you can put in a report. Never report something as verified until you have found it through at least two separate methods.

**Document as you go.** The evidence exists in the moment you find it. Websites go offline. Pages get edited. Screenshots taken now are worth infinitely more than screenshots you wish you had taken yesterday.

### What OSINT Is Not

- It is not hacking. Every tool in this guide accesses public or legitimately licensed data.
- It is not infallible. Data can be stale, mislabeled, or refer to a different person with the same name.
- It is not a replacement for fieldwork. OSINT tells you where to look. Your boots still need to hit the ground to verify.

---

## Chapter 2: Legal and Ethical Foundations

As a licensed PI, you already operate under legal constraints. OSINT adds a digital dimension to those obligations. The tools are powerful — which makes understanding their limits more important, not less.

### The Permissible Purpose Doctrine

Several federal laws restrict how personal data can be used, even when that data is technically accessible. The key statutes are:

**The Fair Credit Reporting Act (FCRA)** governs the use of consumer reports — credit histories, payment records, and similar financial data. If you use an FCRA-regulated data source (many PI databases pull from these), you must have a permissible purpose. Investigating fraud, locating a debtor for a creditor, or conducting pre-employment screening are all permissible. Personal curiosity is not.

**The Driver's Privacy Protection Act (DPPA)** restricts access to DMV records. Even indirect access — some databases include DMV-derived data — requires a permissible purpose.

**The Gramm-Leach-Bliley Act (GLBA)** protects financial institution data. Like the FCRA, it permits certain professional uses but not general browsing.

**The Computer Fraud and Abuse Act (CFAA)** is the primary federal law against unauthorized computer access. It is not limited to obvious hacking — using someone's credentials to access their account, or accessing a computer system in a way the owner didn't intend to allow, can trigger the CFAA. This is the law you are most likely to accidentally run afoul of.

**Before every search, ask yourself:**
> "If opposing counsel asked me in deposition why I accessed this data, what would I say?"

If you can articulate a clear investigative purpose tied to a client matter, you are almost always on solid ground. If you cannot, stop.

### Data Breach Information: The Critical Line

Accessing breach data (from `DeHashed`, `HaveIBeenPwned`, or similar) is legal. What you do with it determines whether it stays legal.

**Legal:** Using a breach record to identify that john@example.com was also using the username `hawk77` on a gaming platform in 2015, then searching for that username on public social media.

**Illegal:** Using a password hash or plaintext password from a breach to log into any account. This is unauthorized access under the CFAA regardless of whose account it is or why you want in.

**Legal:** Noting that a breach record shows someone registered for a service in 2017, which contradicts their timeline in a lawsuit.

**Illegal:** Contacting someone and threatening to expose their breach data unless they cooperate with you.

The rule is simple: **you can look; you cannot touch.**

### A Note on Social Engineering

This guide focuses on passive research tools. Social engineering — calling someone under a pretext to extract information — is a separate discipline with its own legal constraints that vary significantly by state. Nothing in this guide requires you to deceive anyone to use it.

---

## Chapter 3: Setting Up Your Workspace

A 20-minute investment in setup will protect your clients, protect your license, and make every investigation cleaner.

### Dedicated Investigation Browser

Use a browser exclusively for OSINT work. **Firefox** is the recommended choice — it is free, highly customizable, and not tied to a Google or Apple account.

Download Firefox at firefox.com and treat it as your investigation workstation. Never use it for personal browsing, personal email, or anything not related to casework.

**Install these free extensions:**

**uBlock Origin** — blocks advertising trackers and analytics scripts. When you visit a subject's website from your investigation browser, you don't want that website's analytics pinging back to an advertising network that associates your IP with the subject's site. uBlock mitigates this significantly.

**SingleFile** — saves a complete, self-contained snapshot of any webpage as a single HTML file. Unlike a browser screenshot, SingleFile preserves the full page content, links, and metadata in a format that can be presented as evidence. Press the SingleFile button in your toolbar, and it downloads a perfect copy of the current page.

**User-Agent Switcher** (optional) — lets you change what browser/device identifier your browser reports to websites. Useful when a site behaves differently for mobile vs. desktop users.

### Account Management

Create a dedicated investigation email address (a free ProtonMail account works well). Use this email to register for every tool in this guide. This creates clean separation between your personal identity and your investigation activity.

Keep a secure, encrypted password manager (Bitwarden is free) to track all your tool accounts. You will accumulate more than a dozen logins quickly.

### Case File System

Every investigation needs a home. Create a folder structure on your computer:

```
Cases/
  [Case Name or Number]/
    Notes.txt       (running search log — tool, query, date, result)
    Screenshots/    (raw captures, named by date and source)
    Archives/       (SingleFile saves, Wayback captures)
    Reports/        (drafts and final deliverables)
```

The Notes file is the most important document in the folder. Log every single search — even searches that returned nothing. "Searched `PACER` for John Smith on 2024-03-15. No results found in federal courts." That sentence protects you if your methodology is ever challenged.

### Network Considerations

For sensitive investigations, consider running searches through a **VPN** (Virtual Private Network). A VPN routes your internet traffic through a server in another location, so the target website sees the VPN server's IP address rather than yours. This is a basic but effective privacy measure. Mullvad and ProtonVPN are reputable options.

### Operational Security (OPSEC)

OPSEC is the discipline of protecting your own investigative identity while working. It becomes increasingly important as subjects become more sophisticated — but the basics apply to every investigation from day one.

#### Browser Fingerprinting

A VPN changes your IP address, but your browser also broadcasts a "fingerprint" — a combination of your browser version, installed fonts, screen resolution, timezone, and system settings. Fingerprinting services can recognize and track you across sessions even if your IP address changes between visits.

Mitigations:
- In Firefox, go to **Settings → Privacy & Security** and set Enhanced Tracking Protection to **Strict**. This blocks most fingerprinting scripts.
- Keep your investigation browser at a standard window size (1920×1080 or 1280×720). Unusual window sizes are more fingerprint-unique.
- The **Tor Browser** provides the strongest fingerprint protection but is noticeably slower. Reserve it for your most sensitive queries.

#### Browser Profiles Per Case

Firefox supports multiple browser profiles — completely separate environments with their own cookies, history, and extensions. Create a separate browser profile for each active case. This prevents cross-contamination: if you are logged into a research tool in Profile A and then visit a subject's website in Profile A, the tool may link those two activities in its own logs.

To create a Firefox profile: type `about:profiles` in the address bar and click "Create a New Profile."

#### Virtual Machines

For sensitive investigations, running OSINT work inside a virtual machine (VM) adds a strong layer of isolation. A VM is a sandboxed computer environment running inside your actual computer. If a tracking script or malicious site compromises the VM, it cannot reach your real system.

**VirtualBox** is free and open-source. Basic setup:
1. Download VirtualBox from virtualbox.org
2. Download a free Ubuntu ISO from ubuntu.com
3. Create a new VM, install Ubuntu, and install Firefox inside it
4. Use this VM for your highest-sensitivity work

Mac users on Apple Silicon should use **UTM** (utm.app) instead of VirtualBox — it runs ARM-based virtual machines natively on M-series chips.

#### Sock Puppet Accounts

A sock puppet is an online persona distinct from your real identity that you create and maintain for investigative purposes. A researcher who needs to access a community where a professional profile would be conspicuous might create a persona with a plausible but fictional background to observe that community without revealing their role.

**Legal note:** Creating a persona for passive observation of publicly accessible content is generally lawful for licensed investigators in most jurisdictions. However:
- Using a persona to gain someone's trust and extract information through deception is pretext, which is separately regulated and varies significantly by state.
- Never use a sock puppet to access anything that requires verified identity, such as court filings or licensed services.
- Sock puppet activity should be documented in your case notes: note the persona used, the platform, the date, and what was observed.

To maintain sock puppet accounts properly:
- Build them over time with realistic activity before using them on a case.
- Keep each persona completely siloed: separate device or browser profile, separate email address, separate IP address.
- Never mix persona activity with your personal or professional identity in the same session.

#### Burner Email and Identity Management

A tiered email system keeps your investigation accounts clean and your identities separated:

| Tier | Purpose | Suggested Service |
|------|---------|------------------|
| Professional | OSINT tool registrations under your real identity | ProtonMail (your name or firm name) |
| Persona | Accounts tied to a specific sock puppet | ProtonMail or SimpleLogin alias |
| Throwaway | Single-use signups with no long-term intent | 10-minute mail services |

Store each tier in a separate section of your encrypted password manager. Never log into accounts from different tiers in the same browser session.

#### Counter-OSINT: The Footprint You Leave

When you visit a subject's website, you leave a record in their server logs: the VPN's IP address, your browser user-agent string, and the exact timestamp. A sophisticated subject reviewing their own logs could detect that someone was researching them.

A VPN and a clean browser profile address most situations. For higher-sensitivity queries:
- Use the Wayback Machine or Google's cached version of a page when you need to read content but don't need to visit the live site.
- Route your most sensitive queries through Tor for maximum anonymity.
- Never search a subject's name from your personal Google account — Google logs and associates that query with your identity.

---

## Chapter 4: Tool Deep Dives

> **A note on pricing:** Tool pricing, free tier limits, and interface layouts change frequently. All prices listed in this chapter were accurate at time of writing — verify current pricing at each tool's website before subscribing. Free tiers in particular are often reduced as tools mature.

---

## Hunter.io

**Primary use:** Finding and verifying professional email addresses associated with a company domain

**Best for:** Identifying employees at a business, finding contact information for a specific person at a company, verifying whether a known email address is real and active

**Cost:** Free tier available (verify current search limit at hunter.io — free allowances have changed over time). Paid plans available for higher volume — check hunter.io for current pricing.

---

### What Hunter.io Does

When a company operates a website, its employees tend to use email addresses that follow a predictable pattern — `firstname.lastname@company.com`, `flastname@company.com`, and so on. `Hunter.io` has crawled the public web and collected professional email addresses that have appeared in public documents, websites, press releases, GitHub commits, and similar sources. It uses this data to tell you the email format a company uses and to show you known addresses.

---

### Setting Up Your Account

1. Go to **hunter.io** and click "Sign up free."
2. Enter your investigation email and create a password.
3. The free tier gives you a limited number of searches per month (verify the current limit at hunter.io — this has changed over time). A "search" is one domain search or one email lookup. Verifications do not count against your limit.
4. Once logged in, you'll see four main tools in the left sidebar: Domain Search, Email Finder, Email Verifier, and Bulk tasks.

---

### Domain Search: Finding All Emails at a Company

Domain Search is your starting point when you know a company's website but want to identify people connected to it.

**Step 1:** Click "Domain Search" in the left sidebar.

**Step 2:** In the search field, type the company's domain name — just the domain, no `www` or `https`. For example: `smithconsulting.com`.

**Step 3:** Press Enter. `Hunter.io` will display:
- The email pattern the company appears to use (e.g., `{first}.{last}@smithconsulting.com`)
- A list of email addresses found at that domain, with names, job titles where known, and confidence scores
- The number of total emails found vs. the number visible on the free tier

**Reading the results:**

Each result row shows:
- **Email address** — the full address Hunter found
- **Name** — first and last name associated with that address in public records
- **Job title** — if available from public sources (LinkedIn, company website, etc.)
- **Confidence score** — a percentage from 0 to 100. Above 80 means Hunter is highly confident this is a real, active address. Below 50 means it's a reasonable guess based on the company's pattern but not confirmed.
- **Sources** — click the small document icon to see exactly *where* Hunter found this email address publicly. This is critical — it shows you the source URL, which is your documentation.

**Sorting and filtering:**

On the right side, you can filter by department (Management, IT, Sales, etc.) and sort by confidence score. For investigative purposes, sorting by confidence descending ensures you start with the most reliable leads.

---

### Email Finder: Searching for a Specific Person

If you know someone's name and their employer's domain, Email Finder attempts to construct and verify their specific address.

**Step 1:** Click "Email Finder."

**Step 2:** Enter the person's first name, last name, and the company domain. Example: `John`, `Smith`, `smithconsulting.com`.

**Step 3:** Hunter checks its database and, if it has data on that domain's email format, constructs the most likely address and tells you its confidence level.

**Interpreting the result:**
- A **verified** result means Hunter was able to confirm the address with an inbox check. Highly reliable.
- A **guessed** result means Hunter applied the company's known email pattern to the name. Treat it as a strong lead requiring verification.
- **No result** could mean the person isn't at that company, uses a different name professionally, or Hunter simply hasn't encountered their address publicly.

---

### Email Verifier: Confirming Any Address

The Email Verifier checks whether any email address you provide actually has an active inbox — regardless of where you got the address.

**Step 1:** Click "Email Verifier."

**Step 2:** Paste the email address you want to check.

**Step 3:** Read the result:
- **Valid** — the address exists and can receive mail.
- **Disposable** — the address is a temporary inbox (these services are often used for signups to avoid giving a real address — suspicious in an investigative context).
- **Invalid** — the address does not exist or the inbox is closed.
- **Unknown** — the mail server didn't respond definitively (common with large providers like Google or Microsoft that deliberately obscure this for privacy reasons).

---

### Advanced Features

**Email Pattern Detection:** When you run a domain search, note the email pattern Hunter reports. Even if Hunter doesn't have a specific person on file, knowing the pattern lets you *construct* a likely email address for anyone at that company. If the pattern is `{first}.{last}@smithconsulting.com` and your subject's name is Sarah Johnson, her likely address is `sarah.johnson@smithconsulting.com`. Run it through the Verifier to check.

**Bulk Tasks:** The paid tier allows bulk email finding (upload a spreadsheet of names and domains) and bulk verification. This is useful when you have a list of potential subjects to check efficiently.

**Chrome Extension:** Hunter offers a free Chrome extension. When you visit a company's website, clicking the Hunter icon in your toolbar instantly runs a domain search without going to the Hunter site. Convenient for quick checks while browsing.

---

### Pivot Strategies

- An email address found in Domain Search becomes a seed for **`Epieos`** and **`DeHashed`**.
- A verified email lets you confirm someone's presence at a company in a specific time period if you can date when Hunter collected it (check the Sources for publication dates).
- The "Sources" links are themselves evidence — a press release showing your subject at Company X in 2019 is a discoverable document.

---

### Limitations

- `Hunter.io` only covers professional, business-domain emails. It will not find personal Gmail, Yahoo, Hotmail, or similar addresses.
- Confidence scores are not guarantees. Always verify before relying on an address in a report.
- Large corporations with aggressive privacy policies may have limited coverage.

---

## Whoxy

**Primary use:** Domain registration history and reverse lookups — finding who owns or has owned a domain

**Best for:** Identifying the real owner behind a website, finding all domains registered by a person or email, tracing domain ownership changes over time

**Cost:** Basic WHOIS lookups free. Reverse WHOIS and API access require credits (affordable pay-as-you-go pricing).

---

### What Whoxy Does

Every domain name registered on the internet requires the registrant to provide contact information: name, address, phone number, email. This information is stored in the WHOIS system. Since 2018, most domain registrars allow registrants to hide this data behind WHOIS privacy services — but `Whoxy` has archived historical records from before that privacy was added, making it possible to find the original registration details even when they're now hidden.

Beyond simple lookups, `Whoxy`'s most powerful feature is **Reverse WHOIS**: given a name, email address, or phone number, it returns every domain ever registered with that information. This can surface a web of related business interests that would otherwise be invisible.

---

### Setting Up Your Account

1. Go to **whoxy.com**.
2. Basic WHOIS lookups do not require an account — you can start searching immediately.
3. For Reverse WHOIS, click "Reverse WHOIS" and create a free account. Reverse WHOIS requires purchasing credits ($5 gets you 500 queries).
4. Log in to access the full dashboard.

---

### Standard WHOIS Lookup

**Step 1:** Go to whoxy.com and enter a domain name in the main search bar (e.g., `smithplumbing.net`). Press Enter.

**Step 2:** The result page shows the current WHOIS record. Read each field:

- **Registrant Name:** The person or organization that registered the domain. This may show as "REDACTED FOR PRIVACY" if the registrant used a privacy service after 2018.
- **Registrant Organization:** Business name associated with the registration.
- **Registrant Email:** The email used to register. Often the most useful pivot — this email may appear in breach databases, Hunter searches, and other tools.
- **Registrant Phone:** Sometimes populated, sometimes not.
- **Registrant Address:** Physical mailing address provided at registration. Often real — people provide real addresses for billing purposes even when hiding them publicly.
- **Registrar:** The company through which the domain was registered (GoDaddy, Namecheap, etc.). Registrars can be subpoenaed for account information.
- **Creation Date:** When the domain was first registered. Critical for timeline work — a company claiming to have been founded in 2010 with a domain registered in 2021 needs to explain the gap.
- **Updated Date:** The last time the record was modified. Changes here can indicate rebrandings, ownership transfers, or attempts to hide information.
- **Expiration Date:** When the registration expires. A recently expired or soon-to-expire domain can indicate a dormant or failing business.
- **Name Servers:** The servers that point the domain to its hosting. Name server patterns can link multiple domains (if several domains use the same obscure name server, they may be controlled by the same person).

**Step 3:** Click "WHOIS History" to see previous records for the same domain. This is where you'll often find the registrant's real information from before privacy was added.

---

### WHOIS History: Finding What Was Hidden

This is one of the most consistently productive features for investigators.

**Step 1:** On the domain's result page, look for the "WHOIS History" tab or button.

**Step 2:** Review the timeline of records. `Whoxy` shows each time the record changed, with a full snapshot of what it contained at that time.

**What to look for:**
- Early records (2010-2018 are often fully unredacted) frequently show real names, real addresses, and real phone numbers before the registrant knew to use privacy services.
- Changes in registrant name can indicate ownership transfers — potentially relevant in fraud or asset concealment cases.
- Changes in email address show the registrant's evolution of contact information.

---

### Reverse WHOIS: Finding All Domains Owned by a Person

This is `Whoxy`'s most powerful investigative feature and the primary reason to pay for credits.

**Step 1:** Log in to your `Whoxy` account.

**Step 2:** Click "Reverse WHOIS" in the top navigation.

**Step 3:** Enter your search term. You can search by:
- **Registrant Name** — the person's name as it appeared in WHOIS records
- **Email Address** — the email they used to register domains
- **Phone Number** — their phone number as it appeared in registrations
- **Company Name** — business name used in registrations

**Step 4:** Review results. Each result is a domain name that has WHOIS history matching your search term.

**Reading the results:**

For each matching domain, you'll see:
- The domain name
- The date the match was recorded
- The WHOIS record excerpt that matched your query

**What to look for:**
- Domains you didn't know existed — unexpected business interests
- Domains from different time periods — a domain registered in 2008 may reveal activity the subject claims doesn't exist
- Domains with different registrant names but the same email — aliases or business partners
- Patterns in domain names — someone who registered `bestplumbing.net`, `bestplumbingco.com`, and `besttrade.net` is likely in the trades business, regardless of what they've claimed

---

### Advanced Search and Filtering

`Whoxy` allows you to filter results by:
- **Date range:** Narrow to domains registered in a specific period
- **Domain extension (.com, .net, .org, etc.):** Filter by TLD to focus on commercial vs. organizational registrations
- **Registrar:** See if a subject consistently uses a specific registrar (can help when seeking subpoenas)
- **Live/expired:** Filter to only currently active domains or only expired ones

---

### Pivot Strategies

- A registrant email from `Whoxy` becomes a starting point for **`Epieos`**, **`DeHashed`**, and **`HaveIBeenPwned`**.
- A registrant phone number leads to reverse phone lookups and **`Epieos`**.
- A registrant address can be cross-referenced against property records.
- Name server patterns link multiple domains — search the name server value in `Whoxy` to find other domains using the same infrastructure.
- Domain creation dates build your investigative timeline.
- Registrar information is useful for subpoenas — the registrar holds account records, payment methods, and login IP history.

---

### Limitations

- Privacy services have reduced the quality of post-2018 registrations. Older domains are far more data-rich.
- Names in WHOIS can be falsified at registration. Corroborate with other sources.
- Not all historical records are available for all domains. Coverage varies.

---

## Epieos

**Primary use:** Finding online account associations for an email address or phone number

**Best for:** Building a digital footprint from a single email or phone number, identifying what services someone used, finding linked profiles and usernames

**Cost:** Free tier available (covers Google, Email Checker, and Skype lookups only; results carry a heavy watermark). Full access requires the Osinter plan at €29.99/month, which includes all modules and 30 full-access requests per month. Enterprise pricing available on request.

---

### What Epieos Does

When people sign up for online services, they typically use the same email address or phone number across multiple platforms. `Epieos` queries hundreds of online services to determine which ones have an account associated with a given email or phone number. It can also surface linked Google or Apple account information, which often includes a real name and profile photo.

---

### Setting Up Your Account

1. Go to **epieos.com**.
2. Click "Sign up" and register with your investigation email.
3. The free **Member** tier is functional but limited — it only covers Google account lookups, Email Checker, and Skype, and stamps a heavy watermark on results. For investigative use you will want the **Osinter** plan (€29.99/month), which unlocks all modules including LinkedIn, Facebook, GitHub, phone lookups, and 20+ additional services, with 30 full-access requests per month.
4. Once logged in, you'll see a single search bar on the main page.

---

### Email Search: Building a Digital Footprint

**Step 1:** Enter the email address you want to investigate in the main search bar. Select "Email" from the dropdown if it isn't already selected. Press Enter.

**Step 2:** `Epieos` runs checks in the background. The results load progressively — wait for the full scan to complete before drawing conclusions (it usually takes 30–60 seconds).

**Step 3:** Read the results. Results are organized into categories:

**Google Account Section:**
If the email is tied to a Google account, this section may show:
- **Display name:** The name attached to the Google account
- **Profile photo:** The profile picture, if publicly visible
- **Account type:** Whether it's a personal Gmail or a Google Workspace (business) account
- **Google Maps contributions:** If the user has posted reviews, this links to their public Maps profile — a gold mine of location data and activity patterns
- **Google Calendar:** Public calendars associated with the account

**This is often the single most valuable piece of information `Epieos` returns.** A Gmail address that seemed anonymous may be tied to a Google profile with a real name, photo, and years of Maps activity.

**Account Associations Section:**
A list of services where this email was found or is likely registered. For each:
- The service name and logo
- Whether registration was confirmed or inferred
- A link to the profile if it's publicly accessible

**Breach Section:**
A summary of data breaches this email appears in (less detailed than `HaveIBeenPwned` or `DeHashed` — use those for full breach data).

**Step 4:** Click through each confirmed account association. Many will lead to public profiles with additional identifying information: usernames, bios, linked social accounts, location information, and post history.

---

### Phone Number Search

`Epieos` can also search by phone number, which is often more revealing than email because people are less careful about phone numbers.

**Step 1:** In the search bar, enter the phone number. Use international format with the country code (for U.S. numbers: `+1` followed by the 10-digit number, e.g., `+15551234567`).

**Step 2:** Select "Phone" from the dropdown.

**Step 3:** Review results. A phone number search may reveal:
- **WhatsApp account:** Profile name and photo associated with that number
- **Telegram account:** Username and profile information
- **Signal account:** Whether a Signal account exists (profile limited)
- **Truecaller / Caller ID data:** Crowdsourced name associated with the number
- **Carrier and line type:** Whether it's a mobile, landline, or VoIP number (VoIP numbers used as "real" phone numbers can be a red flag)

---

### Interpreting the Results

**Confirmed vs. Possible:** `Epieos` distinguishes between accounts it has definitively confirmed and accounts it suspects based on indirect signals. Focus on confirmed results first; treat "possible" results as leads to verify.

**Date of last activity:** Where shown, this tells you when the account last had public activity. An account that was active until 2020 and then went dark can establish a timeline.

**Username collection:** As you review results, write down every username you see associated with this email. Each unique username becomes a new pivot point for searching across platforms.

---

### Pivot Strategies

- Every username revealed by `Epieos` becomes a search across social media platforms and `DeHashed`.
- A confirmed Google Maps profile may contain dozens of location-tagged reviews revealing where the subject lives, works, eats, and travels.
- A phone number confirmation via WhatsApp often surfaces a profile photo, which can be reverse-searched with image search tools.
- Confirmed service associations tell you which platforms to request records from in litigation discovery.

---

### Limitations

- Results accuracy depends on how widely the email has been used across the web. Rarely-used emails return sparse results.
- Privacy-conscious subjects who use unique emails for each service will show minimal associations.
- Some confirmed associations are based on sign-in data that may be stale — an account may no longer be active.

---

## HaveIBeenPwned (HIBP)

**Primary use:** Checking whether an email address has appeared in publicly disclosed data breaches

**Best for:** Confirming an email was actively used at specific points in time, identifying what services someone had accounts on, establishing timelines

**Cost:** Completely free. No account required.

---

### What HaveIBeenPwned Does

Security researcher Troy Hunt maintains a database of hundreds of data breaches — incidents where a company's user records were stolen and later published publicly. `HIBP` lets you enter an email address and see every breach that address appears in. It does not show you the actual breach data (use `DeHashed` for that) — but it tells you which breaches, when they happened, and what types of data were exposed.

---

### Running a Search

**Step 1:** Go to **haveibeenpwned.com**. No account or login needed.

**Step 2:** Enter the email address in the large search bar and click "pwned?"

**Step 3:** You'll see one of two results:

**"Oh no — pwned!"** (red screen) — The email appeared in at least one breach. Scroll down to see the full list.

**"Good news — no pwnage found!"** (green screen) — No recorded breaches for this address. Note this is not a guarantee — it means `HIBP` hasn't seen this address in any breach it tracks.

---

### Reading the Breach List

Each breach entry shows:
- **Breach name:** The name of the service that was breached (e.g., "LinkedIn," "Adobe," "Collection #1")
- **Date:** When the breach occurred or when it was discovered/published
- **Breach size:** How many accounts were in the breach
- **Data exposed:** A list of data types included in the breach — this is the most investigatively relevant field

**Common data types and what they mean:**

| Data Type | Investigative Value |
|---|---|
| Email addresses | Confirms the address was registered at this service |
| Usernames | New pivot point — search this username on other platforms |
| Passwords | Establishes a password pattern (use `DeHashed` for actual values) |
| IP addresses | May establish geographic location at time of registration |
| Phone numbers | New data point — run in `Epieos` and reverse lookup |
| Physical addresses | Direct location data |
| Dates of birth | Corroborates or contradicts claimed DOB |
| Names | Real name associated with this email at that service |
| Geographic locations | City or region data |
| Employers | Establishes employment history |
| Social media profiles | Linked accounts to investigate |

---

### Using Breach Dates as a Timeline

The dates on breaches are more useful than they appear. They establish:

1. **The email was actively used** at the breached service around the date shown
2. **The person had an account** at that service — meaning they were a user
3. **A lower bound on the email's age** — if an email appears in a 2012 breach, it existed by at least 2012

**Example:** If a subject claims they didn't start using the internet until 2020, but their email appears in the LinkedIn breach of 2012, that claim is contradicted.

---

### The Pwned Passwords Feature

`HIBP` maintains a separate database of billions of compromised passwords. You can check whether a specific password has appeared in any breach — useful for establishing how commonly a password was used, or whether a password pattern you've identified from `DeHashed` was widely circulated.

**Note:** Never input a password that is currently protecting an account you're authorized to access. Use this only for already-compromised passwords found in breach data.

---

### Pivot Strategies

- Each breach name tells you what services to search for the subject's profile
- Username fields in breaches lead directly to `DeHashed` and social media searches
- Cross-reference breach dates with the subject's claimed timeline in your investigation
- Phone numbers surfaced in breach data become new seeds for `Epieos` and reverse lookups
- A breach from an employer's service can establish when someone worked there

---

## DeHashed

**Primary use:** Full-text search of breach databases, including usernames, IP addresses, and associated data

**Best for:** Finding usernames linked to an email, tracking an alias across platforms, building a comprehensive breach profile

**Cost:** Paid subscription required — check dehashed.com for current pricing, as `DeHashed` has changed its pricing model multiple times. A subscription is essential for regular investigative use.

---

### What DeHashed Does

Where `HaveIBeenPwned` tells you *which* breaches an email appeared in, `DeHashed` shows you the *actual data* from those breaches. It also lets you search by username, IP address, phone number, name, and VIN — not just email — and cross-references your search against its full database simultaneously.

---

### Setting Up Your Account

1. Go to **dehashed.com** and click "Sign Up."
2. Enter your investigation email and create an account.
3. Select a plan. The monthly plan is fine to start; the lifetime plan pays for itself quickly for investigators who use it regularly.
4. Once logged in, you'll see the main search bar and a dropdown for selecting the search type.

---

### Running a Basic Search

**Step 1:** Enter your search term in the main search bar.

**Step 2:** Use the dropdown to specify what type of data you're searching for: Email, Username, IP Address, Name, Address, Phone, or VIN.

**Step 3:** Press Enter. Results load showing each matching record from breach databases.

---

### Reading a DeHashed Result

Each result row represents one record from one breach. The columns are:

- **ID:** `DeHashed`'s internal record ID. Not investigatively useful on its own.
- **Email:** The email address in that record.
- **Username:** The username associated with that account in the breach.
- **Password:** The password, either as plaintext (if the breach stored it that way) or as a hash. **Do not use passwords.** Note patterns only.
- **Hashed Password:** The cryptographic hash of the password. Note the hash type (MD5, SHA-1, bcrypt, etc.) — this tells you how seriously the service took security.
- **Name:** Full name from the breach record.
- **Address:** Physical address if included in the breach.
- **Phone:** Phone number if included.
- **VIN:** Vehicle Identification Number if included (relevant for automotive breaches).
- **Database Name:** Which breach this record came from.
- **Obtained:** When `DeHashed` added this record to its database.

---

### Search Operators and Syntax

`DeHashed` supports field-specific search operators that dramatically increase precision. These are entered in the search bar using the format `field:value`.

**Email search:**
```
email:john.smith@gmail.com
```

**Username search:**
```
username:nighthawk77
```

**Wildcard searching:**
Use `*` as a wildcard in your search term. This is powerful for finding variations.
```
username:nighthawk*
```
Returns: nighthawk77, nighthawk1982, nighthawk_inc, etc.

**Domain search:**
To find all breached records from a specific email domain (useful for corporate investigations):
```
email:@smithconsulting.com
```
This returns every breach record where someone used an `@smithconsulting.com` email — all exposed employees of that company.

**Name search:**
```
name:"John Smith"
```
Quotes force an exact phrase match. Without quotes, it searches for records containing both words anywhere.

**Address search:**
```
address:"123 Main St"
```

**Phone search:**
```
phone:5551234567
```
Try both with and without country codes and formatting variations.

**IP address search:**
```
ip:203.0.113.42
```
Less commonly useful for PI work, but valuable when a subject's public IP address appears in a breach — it may show their approximate location at the time of registration. Note: breach records contain *public* internet IP addresses, not local home network addresses.

---

### Building a Username Chain

The most powerful investigative technique with `DeHashed` is building a username chain. Here's the process:

**Step 1:** Search by the subject's known email address. Note every unique username that appears across all breach records.

**Step 2:** Take each unique username and run it as a new search in `DeHashed`. New usernames may emerge, along with different associated email addresses.

**Step 3:** Search each new email address. This may reveal accounts on services you didn't know the subject used.

**Step 4:** Take the final set of usernames and search them manually on Google, Reddit, Twitter/X, Instagram, and any relevant niche platforms.

**Why this works:** People reuse usernames because they're personally meaningful — often a nickname, a hobby reference, or a combination of their name and birth year. A username used on a gaming forum in 2011 is often still in use on other platforms today.

---

### Understanding Password Information

`DeHashed` will often show you passwords from breaches. You should **never use these to access anything.** But you can use them carefully for investigative purposes:

**Password patterns reveal personality.** If someone uses `HokiesFan2004!` across breaches, this tells you they likely attended Virginia Tech around 2004 and are passionate about sports. This corroborates biographical claims or helps identify a subject.

**Password reuse confirms identity.** If two breach records from different services, different time periods, and different usernames show the same password or password pattern, this is strong evidence they belong to the same person.

**Do not include specific password values in client reports.** Document patterns in your notes but don't expose raw credential data.

---

### Pivot Strategies

- Every unique username from `DeHashed` becomes a search on Google, social media, and gaming platforms.
- Associated phone numbers go into `Epieos` and reverse lookup tools.
- Associated addresses go into property records searches.
- Domain-wide searches (`@company.com`) can identify a company's full breach exposure — useful in fraud investigations.
- Cross-reference breach dates with claimed employment dates and location history.

---

### Limitations

- `DeHashed` contains only publicly released breach data. Private breaches not published on the internet are not here.
- Old or obscure breaches may not be indexed.
- Records can be inaccurate — people lie at signup.

---

## DNS Dumpster

**Primary use:** Mapping the technical infrastructure behind a domain — servers, subdomains, mail providers, and hosting

**Best for:** Understanding a business's online footprint, finding related web properties, identifying hosting providers for subpoenas, visualizing domain infrastructure

**Cost:** Completely free. No account required.

---

### What DNS Dumpster Does

When someone sets up a website, they create DNS (Domain Name System) records that tell the internet where to find their servers, where to deliver their email, and how their various online services connect. `DNS Dumpster` queries these public records and presents them in a readable format, including a visual network map.

---

### Running a Search

**Step 1:** Go to **dnsdumpster.com**. No account needed.

**Step 2:** Enter the domain you want to investigate (e.g., `smithconsulting.com`).

**Step 3:** Review the results table. Results are divided into sections by record type.

---

### Reading DNS Record Types

Understanding what each record type means unlocks the full value of the results:

**A Records (Address Records)**
These map a domain or subdomain name to an IP address. The IP address shown here is the server where the website is hosted.

- Note the IP address — run it in `Shodan` for additional information
- Note the hosting provider listed next to the IP — this is who you'd subpoena for server logs and account information
- Multiple A records may indicate a load-balanced infrastructure or multiple independent services

**AAAA Records**
Same as A records but for IPv6 addresses. Less common but treated the same way.

**MX Records (Mail Exchange Records)**
These specify where the domain's email is delivered. The MX record tells you what email service the company uses.

Common MX patterns and what they reveal:
- `aspmx.l.google.com` → Company uses Google Workspace (formerly G Suite) for email
- `mail.protection.outlook.com` → Company uses Microsoft 365
- `mx.zoho.com` → Company uses Zoho Mail
- A custom MX record (e.g., `mail.smithconsulting.com`) → Company runs its own mail server

This matters because large providers (Google, Microsoft) can be subpoenaed for email records. A company claiming poor record-keeping while using Google Workspace is a useful contrast.

**TXT Records (Text Records)**
These are arbitrary text entries the domain owner has added. They are used for many verification purposes and often reveal significant operational detail:

- `v=spf1...` entries show what mail services are authorized to send email on behalf of this domain — often lists third-party services (marketing platforms, CRMs, etc.)
- `google-site-verification=...` confirms the domain owner has a linked Google Search Console account
- `MS=...` confirms a linked Microsoft/Azure account
- `stripe-verification=...` confirms a Stripe merchant account
- `docusign=...` confirms a DocuSign account
- Entries mentioning specific software, platforms, or services can reveal the company's technology stack

**NS Records (Name Server Records)**
These specify which servers are authoritative for the domain's DNS records. The name servers are typically provided by the domain registrar or a DNS hosting service (Cloudflare, AWS Route 53, etc.).

- If multiple domains share unusual or obscure name servers, they are likely controlled by the same person or organization
- Cloudflare name servers (in the format `[name].ns.cloudflare.com`, e.g., `amber.ns.cloudflare.com`) indicate the domain is using Cloudflare for privacy and security — the real IP may be hidden

**SOA Records (Start of Authority)**
Technical record showing the primary DNS server. The email field often contains a real email address in a slightly mangled format (`admin.smithconsulting.com` instead of `admin@smithconsulting.com`). This email can be a useful pivot point.

---

### Subdomains

Below the record tables, `DNS Dumpster` shows any subdomains it has discovered. Subdomains are extensions of the main domain like `admin.smithconsulting.com` or `portal.smithconsulting.com`.

What subdomains reveal:
- `mail.` or `webmail.` — the company runs their own email server
- `admin.` or `panel.` — an administrative area
- `portal.` or `client.` — a customer-facing portal (often separately searchable)
- `staging.` or `dev.` or `test.` — development environments (often less secured and more revealing)
- `vpn.` — confirms remote access infrastructure
- `shop.` or `store.` — e-commerce presence you might not have known about

---

### The Visual Network Map

Scroll past the tables to find the network visualization. This is a graph diagram showing:
- Your searched domain at center
- Connected servers and their hosting providers branching out
- Subdomains as nodes on the graph
- IP addresses labeled with their geographic locations and hosting companies

**How to use it:**
The map is best used as an overview before diving into the detail tables. Look for:
- Unexpected hosting providers (a domestic company hosting servers overseas)
- Connections between the domain and services you didn't expect
- Geographic clustering or anomalies

**Saving the map:**
Right-click the map image and save it. Alternatively, use SingleFile in your browser to capture the full page. The map is generated dynamically, so it won't save with a simple screenshot — use your browser's full-page screenshot capability or SingleFile.

---

### Pivot Strategies

- IP addresses from A records go into **`Shodan`** for deeper analysis.
- Hosting providers become subpoena targets for server logs and account information.
- Email addresses in SOA records go into **`Epieos`**, **`DeHashed`**, and **`HaveIBeenPwned`**.
- TXT records often surface linked third-party accounts worth investigating.
- Subdomain names reveal business operations and technology to follow up on.
- Name server patterns can link multiple domains to the same controller.

---

## Shodan

**Primary use:** Searching for internet-connected devices and systems associated with a domain, organization, or IP address

**Best for:** Identifying what technology a business is running, finding exposed systems, confirming physical and operational footprint

**Cost:** Free account available with limited results. Paid membership options unlock more results, filters, and downloads — check shodan.io for current plan pricing, as tiers have changed over time.

---

### What Shodan Does

While Google indexes web pages, `Shodan` indexes internet-connected *devices* — servers, webcams, routers, industrial control systems, printers, and anything else with an IP address. `Shodan` connects to these devices and records what they publicly expose: open ports, software banners, server software versions, and sometimes device metadata including manufacturer, location, and even live screenshots of exposed interfaces.

---

### Setting Up Your Account

1. Go to **shodan.io** and click "Sign Up."
2. Register with your investigation email.
3. Strongly consider purchasing a paid membership — this unlocks advanced filters, full result sets, and the ability to download data. Check shodan.io for current plan options and pricing.
4. Once logged in, you'll see the main search bar.

---

### Basic Searches

**Searching by domain:**
```
hostname:smithconsulting.com
```
Returns all devices/servers `Shodan` has found associated with that domain name.

**Searching by IP address:**
Enter the IP address directly in the search bar (e.g., `198.51.100.42`). Returns everything `Shodan` knows about that specific IP.

**Searching by organization:**
```
org:"Smith Consulting LLC"
```
Returns all devices associated with that organization name (as registered with internet authorities). Useful for finding all of a company's internet-facing infrastructure.

**Searching by network range:**
```
net:198.51.100.0/24
```
Returns all discovered devices within a specific IP range. Useful if you have identified a company's IP block.

---

### Understanding a Shodan Result

Click on any result from your search. The device detail page shows:

**Left panel — Basic Information:**
- **IP Address:** The device's public IP address
- **Hostnames:** Domain names pointing to this IP
- **Country / City:** Geographic location of the device based on IP registration data. Note: this is where the IP is *registered*, not necessarily where the device physically sits (a cloud server may be registered in Virginia but physically located in a different state)
- **Organization:** The company that owns this IP block (often an ISP or cloud provider)
- **ASN:** The autonomous system number — a technical network routing identifier. Shared ASNs can indicate devices on the same network
- **Last Update:** When `Shodan` last scanned this device

**Main panel — Ports and Services:**
Each open port is listed with the service data (called a "banner") that `Shodan` received. Common ports and what they indicate:

| Port | Service | What It Means |
|---|---|---|
| 21 | FTP | File transfer server — potentially accessible files |
| 22 | SSH | Secure shell — server management access |
| 23 | Telnet | Outdated, unencrypted management — significant security concern |
| 25/587 | SMTP | Outgoing mail server |
| 80/443 | HTTP/HTTPS | Web server |
| 3389 | RDP | Remote Desktop — Windows remote access |
| 8080 | Alternate HTTP | Often a secondary web server or admin panel |
| 554 | RTSP | Video streaming — often IP cameras |
| 8554 | Alternate RTSP | Also often IP cameras |

**What the banners contain:**
The text data returned from each port often includes:
- Software name and version (e.g., "Apache 2.4.41", "nginx 1.18.0")
- Server hostname
- SSL/TLS certificate information (see below)
- Sometimes configuration data, login prompts, or device model information

**SSL/TLS Certificate Data:**
This is often the most useful section for investigators. When a device serves HTTPS, it presents a certificate that contains:
- **Common Name (CN):** The domain name the certificate was issued for
- **Subject Alternative Names (SANs):** All domain names covered by this certificate — these are often multiple, revealing related domains managed by the same operator
- **Issuer:** Who issued the certificate
- **Validity dates:** When the certificate was issued and when it expires
- **Organization:** Business name used during certificate registration (often real even when WHOIS is private)

A single SSL certificate may contain 5-10 domain names, all associated with the same server — each is a new lead.

---

### Advanced Search Filters

`Shodan`'s search filters let you narrow results precisely. These are added to your search query in the format `filter:value`.

**Filter by country:**
```
hostname:smithconsulting.com country:US
```

**Filter by city:**
```
org:"Smith Consulting" city:"Los Angeles"
```

**Filter by operating system:**
```
hostname:smithconsulting.com os:"Windows Server 2019"
```

**Filter by open port:**
```
hostname:smithconsulting.com port:3389
```
(Finding open RDP ports on a company's servers can be investigatively significant — it means someone is accessing those servers remotely.)

**Filter by product:**
```
product:"Apache httpd" hostname:smithconsulting.com
```

**Filter by before/after date (paid feature):**
```
hostname:smithconsulting.com after:2023-01-01
```

---

### Finding Webcams and Exposed Cameras

Internet-connected cameras that are improperly secured can appear in `Shodan`. This is legal — you are viewing a device that is broadcasting on the public internet.

**Common camera searches:**
```
product:"Axis network camera"
port:554 has_screenshot:true
product:"Hikvision" port:80
```

**What this tells you in an investigation:**
- Confirms physical equipment is present at a location
- Camera metadata (model, firmware) can corroborate or contradict claims about business operations
- Location data associated with the IP can suggest a physical address

**Important:** Viewing the public-facing banner or screenshot of an openly broadcasting camera is legal. Attempting to log in, access its controls, or do anything beyond passive observation is not.

---

### Shodan Maps

Click "Maps" in the top navigation (paid feature) to see a world map of `Shodan` results. You can run a search and see where matching devices are geographically distributed.

**Investigative use:** If a company claims to operate only in the United States but their servers show up in Russia and China on `Shodan` Maps, that's an anomaly worth documenting.

---

### Shodan Alerts (Monitoring)

The paid plan includes "`Shodan` Alerts" — you set up a query (like `org:"Smith Consulting LLC"`) and `Shodan` emails you when it discovers new devices matching that query.

This is the `Shodan` equivalent of `VisualPing` — passive monitoring that alerts you to changes in a subject's internet footprint.

---

### Pivot Strategies

- IP addresses from `Shodan` go into **`DNS Dumpster`** to check what domains resolve there.
- SSL certificate domain names (from SANs) become new domain seeds for **`Whoxy`** and **`DNS Dumpster`**.
- Organization names in IP registration data confirm company identity and can be cross-referenced with corporate records.
- Hosting providers identified via `Shodan` become subpoena targets.
- Open port findings (especially RDP on port 3389) can document remote-access operations.

---

### Limitations

- `Shodan` scans the internet periodically, not in real time. Data may be weeks or months old.
- IP geolocation is approximate and based on registration, not physical location.
- Large cloud providers (Amazon AWS, Microsoft Azure, Google Cloud) show the cloud company as the organization, not the customer.

---

## VisualPing

**Primary use:** Automatic monitoring and alerting when a website or webpage changes

**Best for:** Detecting changes to a subject's website, social media profile, or any public web page without daily manual checking

**Cost:** Free tier (limited monitors, daily check frequency). Paid plans from $10/month.

---

### What VisualPing Does

`VisualPing` visits a web page on a schedule you set, compares the current version to the previous version, and sends you an email alert with a visual side-by-side comparison when anything changes. It shows you exactly what was added, removed, or modified.

---

### Setting Up Your Account

1. Go to **visualping.io** and click "Sign up free."
2. Register with your investigation email.
3. The free plan includes 5 monitors with daily checks. The paid plans increase the number of monitors and allow more frequent checking (down to every 5 minutes on higher tiers).

---

### Creating a Monitor

**Step 1:** From the dashboard, click "Create job" or the blue "+" button.

**Step 2:** Enter the URL of the page you want to monitor.

**Step 3:** `VisualPing` takes an initial screenshot of the page. You'll see the page displayed in the editor.

**Step 4:** Choose your monitoring mode:

- **Full page:** Monitors the entire page for any change. Use this when you want to catch any possible update.
- **Selected area:** You draw a box around a specific section of the page to monitor. Use this when you only care about changes to a specific part — a staff directory, a pricing section, a "Last updated" field.

**When to use Selected Area:** If you're monitoring a news website for a specific story, selecting just the article text avoids false alerts triggered by ads or sidebar content changing. If you're watching a company's "Team" page for staff changes, select just the employee listing.

**Step 5:** Choose check frequency. Options typically include every 5 minutes (high-tier paid), hourly, daily, or weekly. For most investigative monitoring, daily is sufficient and keeps you within the free tier.

**Step 6:** Enter your notification email and click Save.

---

### Reading an Alert Email

When `VisualPing` detects a change, it sends you an email with:
- The URL that changed
- The date and time of the change
- A side-by-side screenshot showing **before** and **after**, with the changed section highlighted in red (removed) or green (added)

**Key detail:** The timestamp in the alert email is your documentation of when a change was detected. Save these emails in your case file immediately. Print to PDF for preservation.

---

### Advanced Settings

**Threshold sensitivity:**
`VisualPing` lets you set how large a change must be before it alerts you. A low threshold (0-5%) catches minor changes like date updates. A higher threshold (20%+) only alerts on major redesigns. Start at the default and adjust based on what you see.

**CSS selectors (advanced):**
For users comfortable with basic web inspection, you can specify a CSS selector to monitor only a specific page element. This is more precise than the visual selection tool. Right-click any element in Chrome → Inspect → right-click the element in the inspector → Copy → Copy selector. Paste that selector into `VisualPing`'s advanced settings.

**Multiple alerts:**
You can set up multiple email addresses to receive alerts on the same monitor — useful for notifying a client or co-investigator simultaneously.

---

### Strategic Monitoring Setup

**Subjects' business websites:** Monitor the homepage, the "About" or "Team" page, and the "Services" or "Products" page. These are most likely to change when a business restructures.

**Public social media profiles:** Some public social media pages can be monitored with `VisualPing`. Twitter/X public profiles, LinkedIn public profiles, and Facebook public pages can be watched for biography changes, new contact information, or new posts.

**Real estate listings:** Monitor property listing pages for price changes, status changes (for sale → pending → sold), or listing removal.

**Legal and regulatory pages:** Secretary of state filings pages, where available publicly, can be monitored for new filings or amendments.

---

### Pivot Strategies

- Changes to a "Staff" page (employee added or removed) can establish employment timeline.
- Changes to a "Services" or "Products" page can contradict claims that a business was inactive.
- Changes to contact information establish when a subject changed their address or phone.
- Side-by-side screenshots from `VisualPing` are self-documenting evidence — they include the date, URL, and visual comparison.

---

## Wigle

**Primary use:** Looking up WiFi network names (SSIDs) to find their physical location

**Best for:** Geolocating a device or person based on a known WiFi network name, corroborating someone's presence at a location, timeline analysis using network connection data

**Cost:** Free account required for full search features.

---

### What Wigle Does

Since 2001, volunteers have been driving through cities and neighborhoods with GPS devices and WiFi scanners, logging every wireless network they detect along with its GPS coordinates. `Wigle` aggregates these logs into a searchable database of billions of WiFi networks worldwide. If someone registered a home network under a recognizable name, and a `Wigle` volunteer drove through their neighborhood, that network is likely in the database with approximate coordinates.

---

### Setting Up Your Account

1. Go to **wigle.net** and click "Register."
2. Create an account with your investigation email.
3. Log in. The main interface is a searchable map.

---

### Basic Network Name Search

**Step 1:** From the main page, click the dropdown menu icon in the top left and select **"Search."**

**Step 2:** In the "SSID" field, enter the network name you're searching for. Network names are case-sensitive in `Wigle` searches, so try variations.

**Step 3:** Leave all other fields blank for a broad search. Click "Filter."

**Step 4:** `Wigle` displays matching networks on the map, clustered by location. Each pin represents a detection of a network with that name.

**Reading a pin result:**
Click any pin to see:
- **SSID:** The network name (confirms your match)
- **BSSID (MAC address):** The hardware identifier of the router. This is unique to a specific physical device.
- **Last time:** When a volunteer last detected this network at this location
- **First time:** When this network was first logged
- **Channel:** Technical WiFi channel — not usually investigatively relevant
- **Encryption:** The security type (WPA2, etc.)
- **Approx. lat/lon:** Approximate GPS coordinates

**Important:** The coordinates are approximate — accurate to roughly 50-200 meters in most cases, depending on how many times the network was detected and with what GPS precision.

---

### MAC Address Search

If you have a device's MAC address (from litigation discovery, a network log, or a device configuration file), you can search for it directly — this is far more precise than an SSID search.

**Step 1:** In the Search form, enter the MAC address in the "BSSID/MAC" field. Format: `XX:XX:XX:XX:XX:XX`.

**Step 2:** This returns the exact network associated with that hardware, including its location history and the SSID it was broadcasting when detected.

---

### Advanced Search Filters

**Date range:** Use the "Last Seen After" and "Last Seen Before" fields to narrow results to a specific time window. This lets you establish whether a network existed during a relevant period.

**Frequency filter:** Filter by 2.4GHz or 5GHz networks. Not usually investigatively significant but can be useful when distinguishing between a router's two broadcast networks.

**Geographic bounding box:** Specify a geographic area (latitude/longitude boundaries) to limit results to a specific neighborhood or zip code region. Useful when you know the approximate location and want to confirm a specific network is there.

**Encryption type:** Filter by network security type. An open (unencrypted) network in a residential area is unusual and potentially notable.

---

### Map Navigation

The `Wigle` map interface works similarly to Google Maps:
- Scroll to zoom in and out
- Click and drag to pan
- The density of detected networks is shown by color — blue/green for sparse, yellow/orange/red for dense coverage
- Zoom in to see individual network pins

At street level, you can often see exactly which house or building a home network was logged at.

---

### Pivot Strategies

- Coordinates from a `Wigle` network lookup can be cross-referenced with Google Maps Street View to visually confirm the location.
- A MAC address confirmed at a specific location corroborates physical presence.
- First/last seen dates establish a presence timeline for a location.
- Network names containing personal information (a family name, pet name, or street address) help confirm the connection to a subject.

---

### Limitations

- Coverage is uneven. Major cities have excellent coverage; rural areas may have minimal or no data.
- Coordinates are approximate. `Wigle` is useful for establishing neighborhood-level location, not an exact address.
- Mobile hotspots move — a mobile device's hotspot will appear wherever the device was when a volunteer scanned it, not a permanent location.
- Networks can be renamed or replaced. An old detection may not reflect the current state.

---

## Clustrmaps

**Primary use:** Searching public US records for people, addresses, property data, and corporate filings

**Best for:** Locating individuals by name or address, researching property ownership and permit history, looking up corporate records and business locations, and finding neighborhood-level public data

**Cost:** Free. No account required for basic searches.

---

### What Clustrmaps Does

`Clustrmaps` has evolved into a public records aggregation platform covering the United States. It pulls from publicly available government and civic records to provide searchable data across four main areas: people, addresses, businesses, and property. For investigators, it offers a fast free-tier starting point for locating subjects and cross-referencing known addresses before moving to deeper sources.

It also retains a website visitor map widget (a small geographic heat map that site owners can install and display publicly), but for investigative purposes the public records search is the primary value.

---

### Setting Up Your Account

No account is required for basic searches. Go to **clustrmaps.com** and use the search bar directly. For full record access on some searches, a free account may be required.

---

### People Search

**Step 1:** On the `Clustrmaps` homepage, select "People" from the search type options, or type a full name directly into the main search bar.

**Step 2:** Enter the subject's first and last name. Add a city or state to narrow results if the name is common.

**Step 3:** Review the results list. Each entry may show:
- **Full name** and known aliases
- **Current and past addresses** — often the most useful field
- **Phone numbers** associated with the record
- **Age and approximate date of birth**
- **Associated individuals** — relatives or co-residents listed at the same address

**Step 4:** Click into a result to see the full record detail, including address history timeline.

**What to look for:**
- Address history — a timeline of where the subject has lived establishes movements and can surface addresses they didn't disclose
- Associated names at the same address — roommates, family members, business partners
- Phone numbers to cross-reference with other tools

---

### Address and Property Search

**Step 1:** Select "Address" from the search options and enter a street address.

**Step 2:** The result may show:
- **Current and past residents** at that address
- **Property ownership records** — owner name and transfer history
- **Building permits** — construction, renovation, and inspection history
- **Registered businesses** at that address
- **Code violations or service complaints** logged against the property

**What to look for:**
- A business address that also appears as a residential address is worth noting
- Permit history can establish when a property was occupied, modified, or commercial activity started
- Multiple businesses registered at a single residential address is a common pattern in fraud cases

---

### Corporate Records Search

**Step 1:** Enter a business name in the search bar.

**Step 2:** `Clustrmaps` may return corporate filing data including:
- Business location and registered address
- Related individuals associated with the business
- Proximity data (nearby businesses at the same address)

This is a quick first-pass check before running deeper searches in Secretary of State databases or `PACER`.

---

### The Visitor Map Widget (Legacy Feature)

Some websites still display a `Clustrmaps` visitor map widget — a small geographic heat map in the site footer showing where visitors are coming from. If you encounter one on a subject's website, click it to view the full geographic breakdown of their audience. This can be useful for contradicting claims about a business's geographic territory, but this feature is limited to sites that have opted into installing the widget.

---

### Pivot Strategies

- Addresses found in `Clustrmaps` people records go into `Whoxy` Reverse WHOIS to check for domain registrations at those addresses.
- Associated names at a subject's address become new subjects to search in `PACER` and `DeHashed`.
- Business registrations at a residential address are worth checking against state Secretary of State filings.
- Permit history on a property can establish occupancy timelines relevant to insurance or fraud investigations.

---

### Limitations

- Coverage is US-only. Not useful for international subjects.
- Data is aggregated from public records and may lag by months or years.
- Always verify addresses and identities against a second source before including in a report — public records aggregators can contain errors or conflated records from people with similar names.

---

## PACER

**Primary use:** Accessing federal court records — civil cases, criminal cases, and bankruptcies

**Best for:** Finding federal litigation involving a subject, researching bankruptcy history, locating judgments and settlements, accessing federal criminal case documents

**Cost:** Free account. Billed at $0.10 per page — accounts with less than $30 in quarterly charges are not billed at all. Light users pay nothing.

---

### What PACER Does

`PACER` (Public Access to Court Electronic Records) is the federal government's official system for public access to U.S. federal court filings. It covers:
- **U.S. District Courts** (federal civil and criminal trials)
- **U.S. Bankruptcy Courts** (all Chapter 7, 11, and 13 filings)
- **U.S. Courts of Appeals** (appellate cases)
- **The U.S. Supreme Court** (limited)

Every document filed in these courts — complaints, motions, exhibits, orders, judgments, settlements — is in `PACER`. This is primary source material.

---

### Setting Up Your Account

1. Go to **pacer.gov** and click "Register for an Account."
2. Select "Attorney/Individual filer" or "Public" — for PIs, "Public" is appropriate.
3. Complete registration. You'll receive a confirmation email to verify your account and set up access.
4. Log in and change your password.
5. Note: `PACER` has a separate login system from most government websites. Save your credentials carefully.

---

### The PACER Case Locator

The **`PACER` Case Locator** is your most important starting point. It searches across *all* federal courts simultaneously, rather than searching each court individually.

**Step 1:** From the `PACER` homepage, click "Find a Case" and then "`PACER` Case Locator."

**Step 2:** You'll see a search form. The most useful fields are:

**Personal Name search:**
- Enter last name and first name. You can search with just a last name for broader results.
- Use wildcards: `Sm*` matches Smith, Smythe, Smiley, etc.

**Business Name search:**
- Select "Business" in the Party Type dropdown
- Enter the business name. Again, wildcards help: `Smith Consulting*` catches variants.

**SSN (Social Security Number):**
- Last 4 digits only are typically used for verification, not search
- A partial SSN match can narrow results when common names return many hits

**Date of Birth:**
- Adding a DOB dramatically reduces false positives for common names

**Filed date range:**
- Narrow to a relevant time period to reduce result volume
- Expand the range if you're not finding expected results

**Case type:**
- **cv** = Civil
- **cr** = Criminal
- **bk** = Bankruptcy
- Leave blank to search all types simultaneously

**Step 3:** Review the results. Each row shows:
- Court (the specific federal court district)
- Case number
- Case title (parties' names)
- Date filed
- Case type

**Step 4:** Click any case title to go to that court's `PACER` portal and view the full docket.

---

### Navigating a Docket Sheet

A **docket sheet** is the table of contents for a case — every filing listed in chronological order. Reading a docket sheet efficiently takes practice.

**Step 1:** From the Case Locator result, click through to the case. You may need to log in to the specific court's `PACER` portal.

**Step 2:** On the case page, click "Docket Report."

**Step 3:** Select a date range (broad at first) and click "Run Report."

**Reading the docket:**

Each row shows:
- **Date:** When the document was filed
- **# (document number):** Click to view or download the document ($0.10/page, capped at $3.00 per document regardless of length — a 200-page filing costs the same as a 30-page one)
- **Docket text:** A brief description of what the filing is

**Key documents to look for:**

| Docket Text | What It Is | Why It Matters |
|---|---|---|
| Complaint | The filing that started the lawsuit | States all the allegations — the most informative first document |
| Answer | Defendant's response | Shows which allegations were admitted or denied |
| Motion for Summary Judgment | Either side asking court to decide without trial | Contains extensive factual arguments and evidence |
| Deposition transcripts | Filed as exhibits | First-person testimony under oath |
| Settlement Agreement | Resolution of the case | Sometimes filed publicly — contains terms |
| Final Judgment | Court's final decision | Shows the outcome and any monetary amounts |
| Bankruptcy Petition (Schedule A-J) | Asset and liability disclosure | Comprehensive financial disclosure under oath |

---

### Bankruptcy Searches

Bankruptcy filings are particularly valuable for financial investigations. When someone files for bankruptcy, they must disclose under oath:

- **Schedule A/B:** All real and personal property owned
- **Schedule C:** Property claimed as exempt
- **Schedule D:** Secured debts (mortgages, car loans)
- **Schedule E/F:** Unsecured debts (credit cards, medical bills, personal loans)
- **Schedule G:** Active contracts and leases
- **Schedule H:** Co-debtors
- **Schedule I/J:** Monthly income and expenses
- **Statement of Financial Affairs:** Business income for the past 2 years, payments to creditors, prior lawsuits, and more

This is among the most comprehensive financial disclosures a private citizen ever makes. For asset investigation or financial fraud cases, a bankruptcy filing is invaluable.

**To search specifically for bankruptcies:**
In the `PACER` Case Locator, set Case Type to `bk` before searching.

---

### Federal Criminal Record Searches

**Step 1:** In the `PACER` Case Locator, set Case Type to `cr` and search by name.

**Step 2:** Federal criminal cases include indictments, plea agreements, and sentencing documents — all publicly accessible.

**Important caveat:** `PACER` covers only **federal** criminal cases. State court criminal records are not in `PACER`. For state-level criminal records, you'll need to search each state's court access system separately. Most states now have an online portal, though coverage and cost vary by state.

---

### Party Type Searching

Use the Party Type filter to find your subject in a specific role:

- **Defendant (dft):** Was sued or criminally charged
- **Plaintiff (pla):** Filed the lawsuit
- **Debtor (db):** Filed for bankruptcy
- **Trustee:** Was appointed to manage a bankruptcy estate

Searching for someone only as a defendant shows you one picture; searching all party types shows the full litigation history.

---

### Pivot Strategies

- Attorney names from `PACER` filings can be searched in state bar directories to find other cases they worked on (which may involve your subject).
- Co-defendants in criminal cases reveal associates.
- Case numbers from `PACER` can be cross-referenced with news searches to find media coverage.
- Addresses and employers stated in filings establish historical facts.
- Exhibits filed in civil cases can include contracts, email printouts, financial statements, and photographs — all public.

---

## Carnet.ai

**Primary use:** Identifying a vehicle's make, model, generation, and color from a photograph

**Best for:** Surveillance work where you have a photo of an unknown vehicle and need to document or identify it, corroborating witness descriptions of a vehicle, and producing accurate vehicle descriptions for reports

**Cost:** Free demo available on the website. API access for higher volume use requires contacting the company directly at api@carnet.ai. A free tier is available for personal or educational projects.

---

### What Carnet.ai Does

`Carnet.ai` is an AI-powered vehicle recognition tool. You provide a photograph containing a car, and the platform returns the vehicle's make, model, generation, color, and camera angle — with confidence percentages for each result. It covers over 300 car brands and 3,100+ models manufactured since 1995, with reported accuracy above 97%.

For investigators, this is a practical tool for surveillance cases. If your field work produces photographs of an unknown vehicle — at a subject's home, a meeting location, or a scene — `Carnet.ai` can give you a documented, AI-verified vehicle description to include in your report.

---

### Using the Web Demo (No Account Required)

`Carnet.ai` offers a drag-and-drop demo directly on their homepage. No registration or API key is needed to test it.

**Step 1:** Go to **carnet.ai** in your investigation browser.

**Step 2:** On the homepage, you will see example car images and a drop zone. Either click one of the provided example images to see how the tool works, or drag your own photograph into the drop zone.

**Step 3:** The tool processes the image and returns:
- **Make and model** — the vehicle manufacturer and specific model name
- **Generation** — the production year range for that body style (e.g., "2018–2022"), which narrows down the vehicle's age
- **Probability score** — the AI's confidence in each identification, shown as a percentage
- **Color** — the vehicle's detected color
- **Angle** — the camera angle the photo was taken from (front, rear, side, etc.)

**Step 4:** Screenshot the result page. The output makes a clean exhibit for a report — it documents the vehicle identification with a confidence level, which is more defensible than a subjective human description.

---

### What the Results Tell You

**Generation range** is often the most investigatively useful field. Knowing a vehicle is a "2018–2022 Ford F-150" narrows the registered vehicle population significantly when cross-referencing with DMV records or other databases.

**Probability score** matters for your report. A 94% confidence result on make and model is credible to include. A 61% result should be noted as a probable identification, not a confirmed one.

**Multiple results:** `Carnet.ai` sometimes returns more than one possible match ranked by probability. If the top result and second result are both plausible, document both and note the uncertainty.

---

### Practical Tips for Better Results

- **Use the clearest available photograph.** The tool performs best on images where the vehicle occupies a significant portion of the frame and the body panels are visible.
- **Avoid heavily obscured images.** Partial views, extreme angles, or images where the vehicle is mostly blocked will return lower confidence scores or no result.
- **Crop to the vehicle before uploading.** If your surveillance photo contains a vehicle plus a lot of background, cropping tightly to the car improves accuracy.
- **Try multiple frames.** If you have video footage, extract several frames and test the clearest one.

---

### Pivot Strategies

- A confirmed make, model, and generation narrows the field for DMV-based searches or subpoenas for registered owner information.
- Vehicle color plus make/model plus a known location can be cross-referenced with parking records, toll records, or other location data in litigation.
- A generation range establishes a window for when the vehicle was manufactured — useful when a subject claims a vehicle was purchased at a specific time.
- Document the `Carnet.ai` result screenshot alongside your original surveillance photograph in the case file as a matched pair.

---

### Limitations

- Coverage is strongest for passenger cars and light trucks manufactured since 1995. Older vehicles, heavy commercial vehicles, and highly modified vehicles may return lower accuracy or no result.
- The tool identifies the vehicle type — it cannot read license plates. Plate-based identification requires separate tools or law enforcement resources.
- A high confidence score identifies the model, not the specific vehicle. Two identical make/model/generation vehicles of the same color are indistinguishable by this tool alone.

---

## Chapter 5: Social Media Intelligence (SOCMINT)

Social media platforms are among the richest investigative surfaces available. People voluntarily publish their location, relationships, daily routine, beliefs, and employment history in a format that is searchable, linkable, and — when preserved correctly — admissible as evidence.

This chapter covers the major platforms you will encounter in PI work and the practical techniques for each.

---

### The SOCMINT Mindset

Three principles apply across all social media investigations before you open any platform:

**Everything is a data point.** A post about a restaurant visit contains a location. A comment about a concert establishes a date and city. A tagged photo establishes a relationship. Nothing in someone's public social media presence is trivial until you can prove it is irrelevant to your case.

**Platforms have memory.** Even deleted content is often recoverable through cached versions, Wayback Machine captures, third-party aggregators, or screenshots taken by other users. Never assume that a deleted post no longer matters.

**Context changes meaning.** A photo of someone at a beach tells you little on its own. A photo of someone at a beach on a date when they claimed to be bedridden with a work injury changes everything. The platform provides the image; investigation provides the context.

---

### LinkedIn

**Best for:** Employment history verification, professional network mapping, business affiliation research

LinkedIn is the most reliable source for verifying a subject's claimed employment history. People maintain their own profiles and have professional incentives to keep them accurate — which also means they are more likely to update them when their situation changes.

**What to look for:**

*Current and past employment* — compare against what the subject has told your client. Note gaps, overlapping dates, or positions omitted from other disclosures.

*Education claims* — note institution, degree, and graduation year. Institutions can often be contacted to verify enrollment and degree conferral.

*Connections and network size* — "500+ connections" indicates an established professional presence. A brand-new account with a handful of connections warrants scrutiny on timing.

*Recommendations and endorsements* — individually weak, but they establish the names of people in the subject's professional orbit who may be worth contacting or cross-referencing.

**Search techniques:**
- LinkedIn's native search by name, company, and location handles most cases.
- If a profile is private or limited, try `site:linkedin.com/in "First Last"` in Google — Google often holds a cached version indexed when the profile was more public.
- Profile URLs follow the pattern `linkedin.com/in/[username]` — if you know a likely username, test it directly.

---

### Instagram

**Best for:** Location intelligence, social network mapping, lifestyle and activity documentation

Instagram's visual format means subjects share location data, relationships, and daily patterns far more freely than they would in text.

**What to look for:**

*Tagged locations* — Instagram's location tags place a subject at a specific venue with a timestamp. A map of tagged locations over time builds a geographic activity pattern.

*Tagged photos by others* — other people tagging your subject places them at events and locations that the subject may not have chosen to publish themselves.

*Bio links* — Instagram bios frequently contain links to other platforms, business websites, or contact information. These are direct pivots.

*Story highlights* — highlight reels often contain content going back years that subjects have forgotten they published. Review these systematically.

*Followers and following* — the people a subject comments on, tags, and interacts with regularly are their active relationships. Recurring interactions are more significant than passive follows.

**Search techniques:**
- Google: `site:instagram.com "First Last"` or `site:instagram.com "username"`
- Instagram's native search by name and location tag
- If the account is private, check whether tagged friends have tagged the subject in their own public posts

---

### Facebook

**Best for:** Older subjects, personal relationship mapping, location and check-in history

Facebook skews toward older demographics and may yield more for subjects over 40. Privacy defaults have tightened substantially, but historical content — check-ins, photo tags, group memberships — often remains visible.

**What to look for:**

*Check-ins* — Facebook check-ins are frequently still public even when other content is restricted. They create a timeline of physical locations tied to timestamps.

*Friends list* — if public, this is one of the most complete relationship maps available, spanning both professional and personal connections that LinkedIn will not show.

*Group memberships* — groups visible on a profile reveal interests, affiliations, and communities. A business owner in a "Chamber of Commerce" group is very different from a business owner in a "Judgment Debtors Network" group.

*Events* — event RSVPs and attendances establish the subject's presence at specific places and times, and who else was there.

**Search techniques:**
- Name plus city plus employer combinations in Facebook's native search.
- Google: `site:facebook.com "First Last" "City"` surfaces indexed posts and About pages.
- Profile URLs: `facebook.com/[username]` or `facebook.com/[numeric ID]`.

---

### Reddit

**Best for:** Anonymous username research, candid admissions, geographic and occupational clues

Reddit is where people say things they would not say under their real names. Anonymous accounts often reveal genuine beliefs, location details, personal circumstances, and relationships that a subject would never post on LinkedIn.

**What to look for:**

*Post and comment history* — a Reddit account's complete public history is sortable by date, subreddit, and content type. Read it chronologically for:
- Geographic references ("I live in [city]..." or location-specific subreddits)
- Relationship disclosures ("My wife/employer/landlord...")
- Employment details ("At my workplace we..." or field-specific subreddits)
- Self-identifiers that match other known information about the subject

*Subreddit participation* — the communities someone participates in reveal interests, professional field, and sometimes employer. A user active in a highly specialized medical subreddit who also posts in a specific city's local subreddit provides two corroborating data points.

*Account age and karma* — a throwaway account with one post is different from a seven-year account with tens of thousands of karma. Account age and activity volume indicate the degree of investment in that persona.

**Search techniques:**
- `reddit.com/user/[username]` to see all public posts by a user
- Google: `site:reddit.com/user/[username]` for indexed post content
- Google: `site:reddit.com "identifying phrase or username"` to find posts mentioning a name or username

---

### TikTok

**Best for:** Younger subjects, video-based documentation, location intelligence from background details

TikTok's investigative value is primarily in video. A video captures far more than a photo — background signage, voice, recognizable locations, and secondary individuals in frame.

**What to look for:**

*Video backgrounds* — license plates, business signage, street names, visible landmarks, and interior details of a home or workplace visible in frame establish a subject's location and environment.

*Location tags* — TikTok supports post-level location tags similar to Instagram. Check for these on any video.

*Account bio and linked accounts* — bio links are direct pivots to other platforms and contact information.

*Duets and collaborations* — the accounts a subject actively creates content with represent real relationships, not just passive social connections.

**Search techniques:**
- TikTok's native search by name and username
- Google: `site:tiktok.com "@username"` for indexed content
- Profile URL: `tiktok.com/@[username]`

---

### Telegram

**Best for:** Username correlation, public channel research, community affiliation

Telegram sits at the intersection of social media and messaging. Public channels and groups are fully accessible and searchable. Private content is not reachable through OSINT methods.

**What to look for:**

*Username research* — Telegram usernames (`@username`) are unique identifiers that appear in public posts, forum mentions, and group member lists. A username found in `DeHashed` or a forum post may be the same person's Telegram handle.

*Public group membership* — some subjects are members of publicly visible groups related to their industry, community, or interests. Member lists in public Telegram groups are visible to anyone.

*Channel content* — public Telegram channels are archives of broadcast content. A subject who runs or frequently posts in a public channel has created a searchable, dated public record.

**Search tools:**
- Telegram's native search at t.me
- Google: `site:t.me "[username or phrase]"`
- TGStat (tgstat.com) and Telemetr.io index public channels and provide search and analytics across the platform

---

### Discord

**Best for:** Username pattern matching, gaming and hobbyist community research, community affiliation

Most Discord servers are private, but public servers are indexed on third-party directories and their content is searchable externally.

**What to look for:**

*Username patterns* — Discord usernames frequently match usernames on other platforms. A Discord handle found in an external forum post or a GitHub profile is a direct pivot.

*Public server participation* — public Discord servers are listed on directories like Disboard.org. If a subject is associated with a particular community, their server may be publicly listed and browsable.

*External references* — Discord usernames are often published outside Discord: in game community forums, GitHub profiles, Reddit posts, and social media bios. A breach record containing a Discord handle is an unusually direct identifier.

**Search techniques:**
- Google: `"username"` combined with known platform associations
- `site:discord.com "username"` for indexed server invites and profiles
- Disboard.org for public server directory search

---

### Cross-Platform Username Correlation

Proving that accounts on different platforms belong to the same person is one of the most valuable SOCMINT techniques.

**Sherlock** is a free, open-source command-line tool that checks a single username against hundreds of platforms simultaneously. If a subject uses `hawk_eye_82`, Sherlock reports every site where that username exists.

Basic setup (requires Python, run once from Terminal):
```
pip install sherlock-project
sherlock hawk_eye_82
```

**WhatsMyName** (whatsmyname.app) provides the same capability through a browser interface without requiring installation.

A username match alone is not proof — many people share common usernames. The evidentiary standard is corroboration: the same username across multiple platforms, combined with at least one piece of confirming detail (shared profile photo, shared biographical detail, shared location reference) on two or more of those platforms.

---

### Preserving Social Media Evidence

Social media evidence requires extra care because of how quickly it disappears.

**For profiles and posts:** Screenshot the full page with the URL visible in the address bar. For individual posts, capture the post permalink URL. Record the date and time of capture.

**SingleFile** captures rendered profile pages and posts as complete, self-contained HTML files — far more complete than a screenshot.

**Archive.today** (archive.ph) archives rendered pages including JavaScript-generated content. It is faster than the Wayback Machine for social media and captures Instagram and Twitter pages more completely.

**For video content** (TikTok, YouTube): note the full URL, capture a screenshot, and use screen-recording software to create a video record of the content. Video evidence often cannot be adequately captured by any other method.

Name all social media evidence files with the same convention used elsewhere: `YYYY-MM-DD_Platform_Subject_Description`.

---

## Chapter 6: Investigation Workflows

The real power of OSINT is in chaining tools together. These workflows demonstrate how to connect the tools from this guide in realistic investigative scenarios.

---

### Workflow A: Skip Trace Starting From an Email

**Starting data:** `j.morrison1968@gmail.com` — known email for a subject who has moved without a forwarding address.

**Step 1 — Confirm the email is active:**
Run the address through `Hunter.io`'s Email Verifier. If invalid, the investigation starts differently. If valid, proceed.

**Step 2 — Check breach history:**
`HaveIBeenPwned`: note which breaches appear and what data types were exposed. Note any breach dates — establishes activity timeline.

**Step 3 — Pull full breach data:**
`DeHashed`: search the email. Record every unique username. Note any phone numbers or addresses in breach records. Record password patterns (do not use them) for identity confirmation.

**Step 4 — Map the digital footprint:**
`Epieos`: enter the email. Check for Google account association — if found, a profile photo and real name confirm identity. Note all service associations. Run any discovered phone numbers back through `Epieos`.

**Step 5 — Username chain:**
Take every unique username found in `DeHashed` and `Epieos`. Search each one on Google (e.g., `"jmorrison68" site:reddit.com` using the exact username in quotes), Reddit, Twitter/X, and Instagram. Document every hit.

**Step 6 — Public records search:**
Take the confirmed real name from Step 4 and search it in `Clustrmaps` (People Search). Review address history, associated phone numbers, and co-residents listed at the same addresses. Address history is your most direct path to a current location for fieldwork follow-up.

**Expected outcome:** A current or recent email address, associated phone numbers, likely city of residence based on platform activity, possible employer from LinkedIn or professional profiles, and leads for fieldwork.

---

### Workflow B: Business Background Investigation Starting From a Domain

**Starting data:** `premierconsulting.net` — website for a company your client is considering partnering with.

**Step 1 — WHOIS history:**
`Whoxy`: look up the domain. Note registration date, registrant email, and registrant name. Run Reverse WHOIS on the registrant email — how many other domains does this person or company control?

**Step 2 — Map the infrastructure:**
`DNS Dumpster`: enter the domain. Screenshot the network map. Note hosting provider, email service (from MX records), and any third-party services mentioned in TXT records. List all subdomains.

**Step 3 — Server analysis:**
Take the IP addresses from `DNS Dumpster`'s A records. Enter each in `Shodan`. Read the SSL certificate's Subject Alternative Names — document all associated domains. Note software versions and any exposed services.

**Step 4 — Federal records check:**
`PACER` Case Locator: search the business name and any individual names found so far. Check for civil litigation, criminal cases, and bankruptcies.

**Step 5 — Employee identification:**
`Hunter.io` Domain Search: enter the domain. Document all known email addresses and names. Note when Hunter says addresses were last verified.

**Step 6 — Change monitoring:**
`VisualPing`: set up monitors on the homepage and the "About" or "Team" page. If the business changes its story while your investigation is ongoing, you'll know.

**Expected outcome:** True ownership of the business, full litigation history, related business interests, key employees' contact information, and a documented baseline of the company's web presence.

---

### Workflow C: Online Identity Investigation Starting From a Username

**Starting data:** `hawk_eye_82` — a username your subject used in a fraudulent online transaction.

**Step 1 — Breach search:**
`DeHashed`: search `username:hawk_eye_82` and variations (`username:hawkeye82`, `username:hawk*82`). Document all associated email addresses, names, and password patterns.

**Step 2 — Email investigation:**
For each email address found, run through `HaveIBeenPwned` and `DeHashed`. This may uncover additional usernames or reveal when/where accounts were active.

**Step 3 — Platform search:**
Search `"hawk_eye_82"` on Google (include the quotes for exact match). Check Reddit, Twitter/X, Instagram, TikTok, LinkedIn, GitHub, and any relevant specialized platforms for your case. Many platforms display usernames in URLs — `reddit.com/user/hawk_eye_82` will tell you immediately if the account exists.

**Step 4 — Profile analysis:**
For any active profiles found, document all public information: bio, location listed, post history, followers and following (who they interact with), linked accounts.

**Step 5 — Account correlation:**
`Epieos`: if you have an email address, run it to find all associated accounts. Cross-reference with what you found via username search.

**Expected outcome:** Real identity behind the username, associated email addresses, geographic clues from platform activity, and a network of connected accounts.

---

## Chapter 7: Analytical Methodology

**What separates an investigator from a researcher is what they do with information after they find it.**

Collecting data is only the first half of an investigation. The second half — analyzing it, testing it, and drawing supportable conclusions — is where the real investigative work happens. This chapter introduces structured approaches to analysis that professional intelligence analysts use, adapted for the scale and context of PI work.

---

### The Intelligence Cycle

All intelligence work, from national security to insurance fraud, follows the same fundamental cycle:

**1. Planning** — Define what you are trying to answer. Before you open a browser, write down the key questions your investigation needs to resolve. "Did this person actually live at this address between 2020 and 2022?" is a better starting question than "find everything about this person." Defined questions produce focused searches. Open-ended searches produce noise.

**2. Collection** — Gather data using the tools and methods in this guide. The quality of your collection depends on how well you defined your questions in the planning step.

**3. Processing** — Organize and evaluate what you collected. This is where you assess what is reliable, what is stale, what is ambiguous, and what is noise. Not everything you collect belongs in your analysis.

**4. Analysis** — Draw conclusions from the processed data. This is the step most investigators skip, moving directly from collection to report-writing.

**5. Dissemination** — Deliver your findings in a form that serves the client's actual need: the written report, the deposition summary, or the recommendation to proceed or stop.

The cycle then repeats: new information generates new questions, which leads to additional collection.

---

### Source Reliability vs. Information Accuracy

These are two separate evaluations, and confusing them is one of the most common analytical errors.

**Source reliability** refers to the source itself — how consistently trustworthy has this source been? A federal court record is a reliable source. A gossip forum is not.

**Information accuracy** refers to whether this specific piece of information, from this source, is true in this instance.

A reliable source can contain inaccurate information. A court record contains only what was filed — it does not verify that what was filed was truthful. An unreliable source can contain accurate information. An anonymous forum post might contain a detail that turns out to be fully verifiable.

**Adapted reliability scale for OSINT:**

| Rating | Source Reliability | Information Accuracy |
|--------|--------------------|---------------------|
| A1 | Completely reliable (official government record) | Confirmed by independent sources |
| B2 | Usually reliable (established platform, real-identity account) | Probably true |
| C3 | Fairly reliable (indirect source, aggregated database) | Possibly true |
| D4 | Not usually reliable (anonymous, unknown provenance) | Doubtful |
| E5 | Unreliable (known for errors or manipulation) | Improbable |

When recording a finding in your case notes, mark both ratings. "Subject's LinkedIn profile (B) states employment at ABC Corp starting 2018 — confirmed by company's team page (A2)." This practice makes your analytical reasoning auditable if your methodology is later questioned.

---

### Confirmation Bias

Confirmation bias is the tendency to interpret new information in a way that confirms what you already believe. It is the most dangerous cognitive error an investigator can make — not because it involves dishonesty, but because it operates automatically and invisibly.

In practice, it looks like this: you are hired to find evidence that a claimant is exaggerating a disability. You find a photo of him lifting a box at a family event. You note it carefully. You find a physician's note confirming the diagnosed condition. You spend less time on it. At the end of the investigation, you have unconsciously built a case around the photo while downplaying the medical documentation.

**Countermeasures:**

*Play devil's advocate after reaching a conclusion.* Actively try to disprove your own theory. What evidence would you expect to find if the opposite were true? Did you look for it with the same effort you put into confirming your original theory?

*Maintain a "contradicting evidence" section in your case notes.* Every piece of evidence that doesn't fit your working theory goes there. If that section is empty, you probably stopped looking too early.

*Ask what a skeptical opposing attorney would say.* If you cannot answer that question convincingly, you are not done.

*Require two independent sources* for any conclusion you include in a report — not two searches from the same database, but two genuinely independent sources.

---

### Analysis of Competing Hypotheses

Analysis of Competing Hypotheses (ACH) is a structured analytical technique developed by the CIA for intelligence analysis. A simplified version applies directly to PI work.

**The process:**

**Step 1 — List all plausible hypotheses.** Write down every reasonable explanation for the situation you are investigating. Include the explanation you believe is most likely *and* the ones you think are wrong. Include at least one hypothesis that would be favorable to the subject. Example:

- (A) The claimant is genuinely unable to work due to the injury.
- (B) The claimant is capable of working but is exaggerating the injury.
- (C) The claimant has a real injury, but it predated the incident in question.

**Step 2 — List your key evidence.** Write down each significant piece of evidence you have collected.

**Step 3 — Score each piece of evidence against each hypothesis.** For each piece of evidence: is it *consistent* with this hypothesis, *inconsistent* with it, or *neutral* (doesn't help distinguish between hypotheses)?

**Step 4 — Look for the inconsistencies.** The hypothesis with the most inconsistencies from your evidence is the least supported. The hypothesis with the fewest inconsistencies is the most supported by your current evidence — regardless of which one seemed most likely before you started.

**Step 5 — Identify the critical gaps.** What evidence, if found, would significantly change the scores? That is where your next collection effort should focus.

ACH does not tell you what the truth is. It tells you which conclusions your current evidence supports and which it does not — which is exactly what you need before writing a report.

---

### Key Assumptions Check

Every investigation rests on assumptions. Most are never stated, which means they are never tested.

A Key Assumptions Check is a simple discipline: write down every assumption embedded in your analysis. Then ask whether each assumption has actually been verified.

*"The email address in this breach record belongs to the subject"* — confirmed, or assumed because the name matches?

*"The address in this people-search record is current"* — how old is the underlying data? Did you check for more recent activity?

*"This LinkedIn profile belongs to the subject and not someone with the same name"* — what specific details confirmed the match?

Untested assumptions that make it into a report are landmines. Finding them before delivery is part of the job.

---

### Distinguishing What You Know, Infer, and Assume

Precision in language is not a stylistic preference — it is legal protection.

| Category | Definition | Example |
|----------|-----------|---------|
| **Known** | Directly observed or documented from a reliable primary source | "`PACER` shows a civil judgment entered against John Smith on March 15, 2022" |
| **Inferred** | A logical conclusion drawn from known facts | "Based on the delivery address in the breach record and the current property record, it is likely the subject still lives in the Chicago area" |
| **Assumed** | Accepted as true without verification | "The email address belongs to the subject" (if not independently confirmed) |

In your reports, use language that reflects this distinction. "The subject *appears to reside* in Chicago based on records dated 2023" is not the same as "The subject *resides* in Chicago." The first is defensible at deposition. The second requires current, verified documentation to support.

---

### When to Stop Searching

There is no such thing as a complete OSINT investigation — you can always run one more search. Knowing when to stop is a judgment call, but three questions guide it:

**1. Have I answered the key questions I defined at the start?** If yes, additional searching is likely scope creep.

**2. Are new searches returning redundant results?** When every new tool confirms what you already know without adding any new data points, diminishing returns have set in.

**3. Will additional information change my conclusions?** If the next five searches are unlikely to alter your report, stop and write the report.

The risk of over-searching is not only wasted time — it is that you surface contradictory information you do not know how to evaluate, creating the temptation to selectively ignore evidence that complicates your conclusions.

---

## Chapter 8: Behavioral and Contextual Analysis

**Data collection tells you what. Behavioral and contextual analysis tells you what it means.**

This chapter covers the practical techniques for building a coherent picture of a subject's behavior, identifying inconsistencies across sources, and turning scattered data points into findings that hold up under scrutiny.

---

### Timeline Construction

A timeline is the backbone of any complex investigation. It takes data scattered across platforms, databases, and records and organizes it into the sequence in which events actually occurred.

**What goes in a timeline:**
- Court filing dates from `PACER`
- Domain registration, transfer, and expiration dates from `Whoxy`
- Breach record dates (when the breach occurred, not when it was reported)
- Platform account creation dates (visible on some platforms and in some breach records)
- Social media post dates and tagged event dates
- Business registration and dissolution dates
- Address record effective dates from `Clustrmaps`
- Any event with a documented date from any source

**How to build it:** Start with a simple chronological spreadsheet — date in the first column, event in the second, source in the third. Sort by date. Even a dozen entries on a single sheet creates immediate analytical value.

**Patterns to look for:**

*Clustering* — events that happen in rapid succession often indicate a triggering life event: relocation, job change, financial crisis, legal action. Five domain registrations in one week is a pattern that warrants an explanation. The same person's ordinary life would not generate that.

*Gaps* — an absence of digital activity during a period when someone should have been active is significant. It can indicate a period of incarceration, medical leave, residence in another country, or deliberate information management. Document the gap and note whether any of your sources explains it.

*Cross-source contradictions* — a subject who claims employment at Company A from 2018 to 2022, whose LinkedIn shows a gap from 2019 to 2021, and whose `PACER` results show a bankruptcy filed in 2020, has three timelines that contradict each other. Each contradiction is a lead that warrants follow-up.

---

### Inconsistency Mapping

Inconsistencies are where investigations break open.

An inconsistency is any case where two or more sources say different things about the same fact. They fall into several categories:

*Identity inconsistencies* — different names, dates of birth, or name spelling variations across records. These may be clerical errors, or they may indicate deliberate identity manipulation. A subject who uses two slightly different middle initials across different documents, consistently, is doing so for a reason.

*Geographic inconsistencies* — a subject claims to live in Dallas, but their WiFi network is geolocated in Phoenix, their phone number carries a Portland area code, and their address history shows a recent lease in Houston. Geographic scatter can indicate transience, or it can indicate that the subject is presenting a false location to different parties for different reasons.

*Timeline inconsistencies* — as covered in the previous section: overlapping full-time employment at two companies, claimed enrollment during a documented period of incarceration, financial disclosures that contradict property records.

*Behavioral inconsistencies* — a person who claims to be unable to walk appears in a tagged photo at a hiking trail. A person who claims to be financially ruined posts regularly from a new vehicle. These are the inconsistencies most commonly used in surveillance-supported civil cases, but OSINT often surfaces them first.

**How to track them:** In your case notes, maintain a separate section titled "Open Contradictions." Every time two sources disagree, document both sources, state what they disagree about, and flag it as unresolved. Do not silently select the version that supports your client's position — an unresolved contradiction documented in your notes protects you; one that surfaces later in opposing counsel's discovery does not.

---

### Digital Behavior Patterns That Indicate Active Concealment

Most people leave a natural, inconsistent digital footprint — different usernames on different platforms, multiple email addresses, forgotten accounts scattered across services they stopped using years ago. A subject whose digital presence is unusually clean, uniform, and minimal often achieved that result through effort.

**Indicators worth noting:**

*Uniform privacy settings across all platforms* — one private social media account is routine. Every discoverable account set to maximum privacy, consistently, across every platform, suggests awareness of OSINT methods.

*Domain privacy on every registration* — WHOIS privacy on a personal domain is normal. Privacy enabled on every business and personal registration over many years, without exception, is a pattern.

*Name variations across records* — a subject who uses slightly different name spellings (John vs. Jon, middle initial vs. no middle initial) in different contexts may be deliberately disrupting name-based searches.

*Recently reactivated old accounts* — a social media account dormant for several years that suddenly resumes activity may have been reactivated by a subject unaware that the account still exists and is indexed. Old posts on that account predate any information-management effort and may contain content the subject would no longer post publicly.

*Wayback Machine removal notices* — it is possible to request removal of content from the Internet Archive. A URL that returns a removal notice rather than historical captures indicates someone was concerned enough to request that specific content not be accessible.

---

### Pattern Recognition Across Sources

Individual data points are observations. Patterns are conclusions.

A single LinkedIn connection to a person means nothing by itself. That same name appearing as a business partner in corporate records, a co-resident in address history, and a co-defendant in a civil lawsuit is a pattern — and that pattern tells a story about the relationship between two people.

**Building a relationship network:**

On paper, in a spreadsheet, or in a basic diagramming tool, map every person connected to your subject:
- Co-residents from address history records
- Business associates from corporate filings and domain registrations
- Named parties in litigation
- Tagged individuals in social media posts
- Emails sharing the same domain or registered at the same address
- People who appear in multiple workflows independently

When the same name surfaces through multiple independent channels, it is a relationship worth examining. Ask: is this relationship declared or hidden? Does it appear in what the subject has told your client? Does it contradict anything?

---

### Assessing Credibility of Online Information

Not everything you find online is accurate. Some of it is outdated. Some of it is wrong. Some of it was placed deliberately to mislead. Evaluating credibility is not a single step — it is a continuous discipline throughout the investigation.

**Questions to apply to any piece of information:**

*Who created it?* A court record was created by the court. A LinkedIn profile was created by the subject. A Wikipedia article was created by an anonymous editor. A reviews aggregator post was created by an unknown third party. The creator's incentive directly affects the reliability of the content.

*When was it created?* An address from a 2017 database record tells you where someone lived seven years ago. Date every data point. Information without a date is not fully evaluated.

*Can it be traced to a primary source?* Aggregated people-search databases compile from other sources — sometimes from each other. Know what the original source is. If you cannot trace a data point to a primary source, treat it as a lead rather than a finding.

*Is it internally consistent?* A business website that claims a 2015 founding date but has domain registration records showing 2021 contains an inconsistency. Self-published content is sometimes internally inconsistent in ways that reveal its unreliability.

*Does it match what independent sources say?* Two independent sources agreeing is evidence. Three independent sources agreeing is a finding you can report with confidence.

---

### The "So What" Question

Every data point you collect should eventually answer one question: **what does this mean for this investigation?**

A subject has a documented address history covering four cities. That is an observation.

The fact that three of those addresses had active fraud complaints filed against the same tenant within six months of the subject's occupancy — that is a finding.

A subject maintains a public Reddit account. That is an observation.

Posts from that account, made three years before the incident in question, describe planning the exact financial scheme that is now being litigated against the subject — that is a finding.

Force yourself to answer the "so what" question before including anything in a report. If you cannot clearly articulate why a piece of information is relevant to the specific matter you are investigating, either you have not done enough analysis to understand it yet, or it does not belong in the report.

The difference between a collection of data and an intelligence product is the answer to that question.

---

## Chapter 9: Evidence Preservation

Evidence preservation is not optional — it is the difference between a successful report and a wasted investigation. Build these habits from day one.

### The Cardinal Rule

**Preserve evidence the moment you find it.** Websites go offline. Pages get edited. Social media posts get deleted. If you find something significant and come back to screenshot it tomorrow, it may be gone.

### Screenshot Standards

A useful evidence screenshot contains:
- **The full URL** visible in the browser address bar
- **A visible timestamp** — either the page's own timestamp or your system clock visible in the screenshot
- **The complete relevant content** — don't crop aggressively; include surrounding context
- **The tool or site name** visible in the screenshot

**Naming convention:** Name screenshots with the format `YYYY-MM-DD_Source_Subject_Description`. Example: `2024-03-15_`Whoxy`_JohnSmith_DomainRegistration.png`. This makes your case folder self-explanatory.

### SingleFile Page Saves

For any web page that is itself evidence (not just a screenshot *of* evidence), use the SingleFile browser extension to save the complete page. SingleFile:
- Preserves the full HTML, CSS, and images in a single file
- Captures the page exactly as it appeared at the time of saving
- Creates a file you can re-open and display in court exactly as it looked

Name SingleFile saves with the same convention as screenshots.

### Wayback Machine Archiving

The Internet Archive's Wayback Machine creates a public, timestamped, permanent copy of any webpage you submit.

1. Go to **web.archive.org/save**
2. Enter the URL of the page you want to preserve
3. Click "Save Page"
4. The resulting URL (`https://web.archive.org/web/[timestamp]/[url]`) is a permanent link to that archived version

This creates an independently verifiable, third-party-archived copy of the page at a specific date and time. This is stronger evidence than a screenshot alone because it cannot be altered by you after the fact.

### Case Notes Log

Your investigation notes should read like a lab notebook. Every entry includes:
- Date and time
- Tool used
- Exact query entered
- Summary of results (including "no results found")
- File names of any screenshots or saves taken

**Example entry:**
```
2024-03-15 14:32
Tool: DeHashed
Query: email:j.morrison1968@gmail.com
Results: 3 breach records. Usernames: "nighthawk77" (LinkedIn breach 2012), 
"jmorrison68" (MySpace breach 2016), "hawk_night" (gaming forum breach 2019).
Associated phone: 555-867-5309 (in MySpace record).
Screenshots: 2024-03-15_DeHashed_Morrison_Breach1.png, [etc.]
```

---

## Chapter 10: Common Mistakes

| Mistake | Why It Matters | Better Practice |
|---|---|---|
| Assuming a name match is the right person | Common names produce many false results | Require 2+ corroborating data points before treating as confirmed |
| Not documenting "nothing found" | Your methodology can be challenged — gaps are unexplainable | Log every search, including negative results |
| Running searches from personal accounts | Ties your personal identity to the investigation | Use dedicated investigation accounts only |
| Skipping evidence preservation | Web content is ephemeral | Preserve immediately: screenshot + SingleFile + Wayback Machine |
| Reporting AI-generated data as verified fact | AI aggregates — it does not verify | Every AI lead requires manual primary source verification |
| Using breach passwords to access accounts | Federal crime (CFAA) | Note patterns only; never attempt login |
| Searching only one name variation | Subjects use middle names, nicknames, maiden names | Search all known name variations and aliases |
| Ignoring negative search results | Absence of evidence is evidence of absence (sometimes) | Document and consider what it means when expected records don't exist |
| Forgetting to check for WHOIS history | Current WHOIS may be private; historical records may not be | Always check historical records, not just current WHOIS |
| Only using one tool for important findings | Single-source findings are fragile | Corroborate through at least two independent tools or sources |

---

## Chapter 11: Cheat Sheet Appendix

---

### Cheat Sheet 1: DeHashed Search Operators

| Operator | Syntax | Example |
|---|---|---|
| Email | `email:value` | `email:john@gmail.com` |
| Username | `username:value` | `username:nighthawk77` |
| Password (hash or plain) | `password:value` | (use carefully, patterns only) |
| Name | `name:"Full Name"` | `name:"John Smith"` |
| Phone | `phone:value` | `phone:5551234567` |
| IP Address | `ip:value` | `ip:203.0.113.42` |
| Address | `address:"value"` | `address:"123 Main St"` |
| VIN | `vin:value` | `vin:1HGBH41JXMN109186` |
| Domain (all emails at a domain) | `email:@domain.com` | `email:@smithco.com` |
| Wildcard | `*` in any field | `username:hawk*` |
| Exact phrase | `"phrase in quotes"` | `name:"John Smith"` |

---

### Cheat Sheet 2: Shodan Search Filters

| Filter | Syntax | Example |
|---|---|---|
| Hostname | `hostname:value` | `hostname:smithco.com` |
| Organization | `org:"value"` | `org:"Smith LLC"` |
| Country | `country:XX` | `country:US` |
| City | `city:"value"` | `city:"Chicago"` |
| Port | `port:number` | `port:3389` |
| Product/Software | `product:"value"` | `product:"Apache httpd"` |
| Operating System | `os:"value"` | `os:"Windows Server"` |
| Network range | `net:x.x.x.x/xx` | `net:198.51.100.0/24` |
| Has screenshot | `has_screenshot:true` | (for exposed interfaces) |
| SSL certificate org | `ssl.cert.subject.cn:value` | `ssl.cert.subject.cn:smithco.com` |
| After date (paid) | `after:YYYY-MM-DD` | `after:2023-01-01` |
| Before date (paid) | `before:YYYY-MM-DD` | `before:2024-01-01` |

---

### Cheat Sheet 3: DNS Record Types Quick Reference

| Record Type | What It Tells You | Investigative Use |
|---|---|---|
| A | Domain → IP address | Hosting provider; run in `Shodan` |
| AAAA | Domain → IPv6 address | Same as A record |
| MX | Email server for the domain | What email service they use |
| TXT | Free-form text entries | Third-party services; account verifications |
| NS | Name servers | Links multiple domains; registrar identification |
| CNAME | Alias pointing to another domain | Related domains; CDN usage |
| SOA | Primary DNS server + admin email | Admin contact email as pivot |

---

### Cheat Sheet 4: PACER Search Quick Reference

| What You're Looking For | How to Search |
|---|---|
| All federal cases involving a person | Case Locator → Party Name → Full name, all case types |
| Federal criminal history | Case Locator → Party Name → Case type: cr |
| Bankruptcy filings | Case Locator → Party Name → Case type: bk |
| Business litigation | Case Locator → Business Name → Case type: cv |
| Cases filed in a date range | Case Locator → Date Filed range |
| Cases where subject was defendant only | Case Locator → Party Type: dft |
| Bankruptcy financial disclosures | Open the bankruptcy case → find Schedules A/B through J |

---

### Cheat Sheet 5: Tool Selection by Starting Data Point

| Starting Data | First Tool | Second Tool | Third Tool |
|---|---|---|---|
| Email address | `HaveIBeenPwned` | `DeHashed` | `Epieos` |
| Phone number | `Epieos` | `DeHashed` | — |
| Domain name | `Whoxy` | `DNS Dumpster` | `Hunter.io` |
| IP address | `Shodan` | `DNS Dumpster` | — |
| Person's name | `PACER` | `Clustrmaps` | `DeHashed` |
| Business name | `PACER` | `Whoxy` (domain) | `Hunter.io` |
| Username | `DeHashed` | Google search | `Epieos` (if email found) |
| Social media username | WhatsMyName | `DeHashed` | Platform native search |
| WiFi network name | `Wigle` | Google Maps (confirm coords) | — |

---

### Cheat Sheet 6: Social Media Platform Quick Reference

| Platform | Best For | Primary Search Method | Evidence Tool |
|----------|----------|----------------------|---------------|
| LinkedIn | Employment history, professional network | Native search + `site:linkedin.com/in "Name"` | Screenshot + SingleFile |
| Instagram | Location intel, relationships, activity | Native search + `site:instagram.com "username"` | Screenshot + Archive.today |
| Facebook | Check-ins, friends list, groups (older subjects) | Native search + `site:facebook.com "Name" "City"` | Screenshot + SingleFile |
| Reddit | Anonymous persona history, candid admissions | `site:reddit.com/user/[username]` | Screenshot + Wayback Machine |
| TikTok | Video-based location/behavior documentation | Native search + `site:tiktok.com "@username"` | Screenshot + screen recording |
| Telegram | Username correlation, public channels | t.me search + TGStat.com | Screenshot + SingleFile |
| Discord | Username patterns, community affiliation | `site:discord.com "username"` + Disboard.org | Screenshot |

**Cross-platform username check:** whatsmyname.app (browser) or `sherlock [username]` (command line)

---

### Cheat Sheet 7: Evidence Preservation Checklist

For every significant finding, complete this checklist before moving on:

- [ ] Full-page screenshot taken (URL visible, timestamp visible)
- [ ] Screenshot named with date, source, subject, description
- [ ] SingleFile save made (for pages that are themselves evidence)
- [ ] URL submitted to Wayback Machine (for important pages)
- [ ] Case notes updated: date, tool, query, result summary, file names
- [ ] Result corroborated (or flagged as unverified lead requiring corroboration)

---

## Chapter 12: Glossary

| Term | Definition |
|---|---|
| **OSINT** | Open Source Intelligence — investigation using publicly available information |
| **WHOIS** | The registration record for a domain name, containing owner contact data |
| **DNS** | Domain Name System — the system that maps domain names to server addresses |
| **DNS record** | An individual entry in a domain's DNS configuration (A, MX, TXT, etc.) |
| **IP address** | A numerical address identifying a device or server on the internet |
| **IPv4** | The older IP address format (e.g., 192.168.1.1) |
| **IPv6** | The newer IP address format (longer, hexadecimal notation) |
| **Port** | A numbered channel on a server for a specific type of traffic (80 = web, 22 = SSH, etc.) |
| **SSID** | Service Set Identifier — the broadcast name of a WiFi network |
| **BSSID/MAC** | The hardware identifier of a specific network device (unique to each device) |
| **Data breach** | An incident where a company's user records were stolen and published |
| **Hash** | A one-way cryptographic transformation of a password; cannot be reversed without cracking |
| **`PACER`** | Public Access to Court Electronic Records — the federal court records system |
| **Docket sheet** | The complete list of filings in a court case, in chronological order |
| **CFAA** | Computer Fraud and Abuse Act — federal law against unauthorized computer access |
| **FCRA** | Fair Credit Reporting Act — governs use of consumer data |
| **DPPA** | Driver's Privacy Protection Act — restricts use of DMV records |
| **Pivot** | Using a finding from one tool as the search input for another |
| **TLD** | Top-Level Domain — the extension at the end of a domain name (.com, .net, .org) |
| **Subdomain** | A division of a domain (mail.company.com is a subdomain of company.com) |
| **ASN** | Autonomous System Number — a unique identifier for a network routing entity |
| **Banner** | The text data a server sends back when `Shodan` connects to it |
| **SSL/TLS certificate** | A security certificate that also contains domain and organization metadata |
| **SAN** | Subject Alternative Names — additional domains covered by an SSL certificate |
| **Entity graph** | A visual diagram of relationships between people, organizations, and data points |
| **Seed data** | The initial data point(s) you start an investigation with |
| **Corroboration** | Confirmation of a finding through a second independent source |
| **SOCMINT** | Social Media Intelligence — OSINT methods applied specifically to social media platforms |
| **Sock puppet** | A fictional online persona created and maintained by an investigator for research purposes |
| **OPSEC** | Operational Security — practices that protect the investigator's own identity and activities |
| **Browser fingerprint** | A unique profile of a browser's settings used to identify and track users across sessions |
| **Virtual machine (VM)** | A sandboxed computer environment running inside a real computer, used for isolation |
| **Confirmation bias** | The tendency to favor information that confirms existing beliefs while discounting contradictory evidence |
| **ACH** | Analysis of Competing Hypotheses — a structured technique for evaluating evidence against multiple possible explanations |
| **Intelligence cycle** | The repeating process of planning, collection, processing, analysis, and dissemination used in intelligence work |
| **Timeline** | A chronological arrangement of dated events across multiple sources used to identify patterns and contradictions |
| **Inconsistency** | Any case where two or more independent sources contradict each other about the same fact |
| **Source reliability** | An assessment of how consistently trustworthy a particular source has been, independent of any specific claim |
| **Information accuracy** | An assessment of whether a specific piece of information from a source is true in the current instance |

---

## Chapter 13: Next Steps

Once you're comfortable with every tool and technique in this guide, these are the natural next areas to develop:

### Google Dorking (Advanced Search Operators)
Google has powerful search operators that surface information not visible through normal searches. Operators like `site:`, `filetype:`, `inurl:`, and `"exact phrase"` let you find specific documents, exposed files, and indexed pages that would otherwise require dozens of individual searches. Google Dorking is free, requires no account, and is one of the highest-value skills to develop after this guide.

### Image Reverse Search and Geolocation
A profile photo or a photo posted by a subject can reveal substantial information. Reverse image search tools (Google Lens, TinEye, Yandex Images) show you where else a photo has been published online. EXIF metadata extraction can pull GPS coordinates directly from image files. Visual geolocation — identifying a location from visual clues in a photo — is a specialized skill that can be decisive in certain cases.

### Maltego
Maltego is a professional-grade link analysis and data visualization platform used by law enforcement and corporate investigators worldwide. It automates the pivot process — connecting tools and databases into a single interface and generating relationship graphs automatically. It has a steeper learning curve than the tools in this guide, but it is the standard tool for complex multi-entity investigations.

### State Court Records
`PACER` covers only federal courts. Each state has its own court records system, varying in accessibility and cost. Developing familiarity with your state's court access portal, and knowing which third-party services aggregate state records, is essential for complete litigation history research.

### Corporate Records and Secretary of State Databases
Every U.S. state maintains public records of registered businesses — LLCs, corporations, and partnerships. These records show registered agents, officers, formation dates, and sometimes member/owner names. Most states provide free online search. Searching corporate records alongside domain registration data creates a powerful cross-reference for business investigations.

---

*This guide is intended for use by licensed private investigators conducting lawful investigations with permissible purpose. Laws governing the use of personal data vary by jurisdiction. Always consult your state's PI licensing statutes and applicable federal law before using any tool or data in an investigation. The author assumes no liability for misuse of the information contained herein.*
