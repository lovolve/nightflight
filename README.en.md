# Nightflight

한국어: [README.md](README.md)

Nightflight is a plugin for Claude Code.
It helps people who build apps alone, without a developer, get to launch.

- If the AI changes the same file many times in one conversation (8 by default), Nightflight tells the AI to stop and review its approach.
- It records decisions, dead ends, and standard methods. The AI picks up these records in the next conversation.
- The cockpit screen shows which stage you are in and what is left.
- It gives guidance for each of the nine stages, from Diagnose to After launch.

Nightflight does not decide for you. It organizes what you need to make each decision.

## What you need

| What | Notes |
|---|---|
| Mac (macOS) | Nightflight runs on Mac. Windows and Linux are not supported. |
| Claude Code | Requires a paid Claude plan (Pro or higher). The free plan does not work. |
| Python 3 | Included with the Mac developer tools (run `xcode-select --install` in Terminal). Without it, most of Nightflight does not run — picking up earlier records, the first-run check, the cockpit, the checks, and license checks all use it. Nightflight tells you at the start of a conversation if it is missing. |

## Install

1. Open Claude Code (the Code tab in the Claude app, or Terminal).
2. Copy all of the text below and paste it into the conversation.

   ```
   Please install the Nightflight plugin.
   Run claude plugin marketplace add lovolve/nightflight in Terminal,
   then run claude plugin install nightflight@lovolve.
   If the claude command is not found, find and use the claude program inside the Claude app.
   If it fails because Apple's developer tools are missing, run xcode-select --install and try again once they are installed.
   When the install finishes, also turn on auto-update: in ~/.claude/settings.json, add "autoUpdate": true to the extraKnownMarketplaces entry for lovolve/nightflight.
   ```

3. If the AI asks for permission to install, answer "yes". This adds outside code to your computer, so one question is normal.
4. When the install finishes, reopen Claude Code.
5. With auto-update on, new versions arrive on their own when you open Claude Code. To turn it on later, say "turn on Nightflight auto-update". If you leave it off, say "update Nightflight" when the cockpit shows an update notice.

### If the install fails

1. Type `/status` in the conversation. If a plugin file is broken, that screen lists it by name (Claude Code 2.1.327 or later; if that line is missing, update Claude Code first).
2. Copy or screenshot that screen and send it to support@lovolve.app. We will tell you what is broken.

### Codex

Codex support is coming soon. For now, use Claude Code.

## First use

1. Open a new conversation. You do not need a product folder yet.
2. Say "Let's start Nightflight".
   - If you are not in a product folder (for example, your home folder), the AI asks for the product name and creates and registers a folder with that name. In the Claude app, it moves the conversation to that folder. In Terminal, it gives you a one-line command to reopen in that folder.
   - If you opened the folder of a product you are already building, the AI registers that folder.
3. In the first conversation, the AI checks this computer and asks a few questions.
4. Say "Nightflight login". You sign up with a Google or Apple account and connect this computer. The free year and your product slots come with that account. We never ask for a card.
5. After that, records and the cockpit update each time this conversation finishes a turn.
6. Once a folder is registered, Nightflight runs in **every conversation you open in it**. You do not need to say anything again in a new conversation. It stays out of folders that are not registered.

## Where records are kept

- Automatic checks add guidance for the AI to each conversation: progress records, writing rules, and commands for cleanup requests. You do not see this text.
- Automatic checks save development words you use yourself on this computer (`~/.nightflight/`), so the AI uses those words as they are instead of rewording them. No notice appears when a word is saved.
- To turn off automatic checks, run `claude plugin disable nightflight@lovolve`. This turns off the whole plugin.
- Records stay in the product folder (`.nightflight/`). Record contents are not sent to the Nightflight server, with one exception: contributions.
  - Contributions happen only after you agree. Before anything is sent, you see each trial-and-error note one at a time, and only the ones you choose are sent.
  - Sent: the notes you chose, the date you chose them, a consent mark, and irreversible tags derived from the product folder and your account. Notes that contain a file path or an app name cannot be chosen.
  - Ask to delete a note you sent, and it is deleted from the server as well.
- The product folder also holds `.nightflight-product`, which contains the product number. Keep this file with your product. It lets the same product use only one product registration, even on different computers.
- In the Claude desktop app, the cockpit opens in the browser panel on the right. A small server on this computer reads your records and shows them. It sends nothing off this computer, and it shuts down after a day with no one viewing it.
- Outside the desktop app (for example, in a terminal), the cockpit asks once before its first upload. If you agree, a copy of your records goes to a private page (artifact) in your Claude account. Only your account and people you share it with can see that page.
  - Uploaded: decisions, dead ends, feature progress, the design table, the section titles and text of your product's architecture document (ARCHITECTURE.md) if it has one, development words you typed yourself, the product folder name, this computer's chip, operating system, memory and storage status, your Claude Code usage limit, your pass and product-slot status, the names and stages of other products registered on this computer, the names of files you keep out of GitHub, and the key names (not the values) in your secrets files.
  - Not uploaded: the values of secrets.
  - If you decline, you use only the cockpit file (`.nightflight/cockpit.html`). To change your mind, say "publish the cockpit".
- The Nightflight server receives only what it needs for stage guidance and license checks: the stage number, the guidance requested, a number identifying this computer (a random number made at install and a one-way value derived from the hardware number), the product number (a random number made at registration), the plan you are changing to, your language, the Nightflight version number, a random request number that stops a request from counting twice, this computer's key if you are signed in (received at sign-in), and, once the product has a product number, a 16-character irreversible value derived from the project's first saved commit and whether another folder on this computer uses the same product number (yes or no). The server also briefly uses an irreversible value derived from your connection address.
- Tool-tip results (for each suggested tool, how often it was suggested and whether you started using it) are sent only if you chose "Send" when first asked.
- To check for a new version, Nightflight reads a public GitHub file once every 6 hours. It sends no records.
- The full list of values and how long they are kept is in the privacy policy on the sales page.

## Price

Prices and plans are on the sales page: https://nightflight.lovolve.app/#price

- **The free plan needs an account.** Sign up with Google or Apple. No card is needed. The free year is given once per account, and reinstalling does not reset it.
- The free plan covers one product per account. A second product needs a paid plan.
- On both paid and free plans, an account can receive up to 40 new stage guidance replies per 24 hours and 60 per 30 days. Getting a guide you already have again does not count.
- After that year, guidance from the server stops. Your records and cockpit stay on your computer.
- Automatic checks, warnings, the cockpit, and records are included in every plan.
- Your Claude subscription is separate. You pay Anthropic directly.
- See the pricing, refund, and terms pages on the sales site for details.

## License

This repository is public but not open source. You may install it, read the code, and build your own products with it. You may not redistribute it. See `LICENSE`.

## Contact

support@lovolve.app

## What is in this folder (for developers)

| Folder | What |
|---|---|
| `hooks/` | Registers sixteen automatic checks. Seven use common event names (so far confirmed only in Claude Code): conversation start (picking up records) · three when you send a message (word list · listening for cleanup requests · handing over cockpit notes) · after a file is edited (repeated-edit warning) · two at the end of each turn (checks · cockpit). Nine run only in Claude Code (`hooks/claude_only.json`): one before a command runs (runs Nightflight's own record commands without asking — consent and send-to-server commands still ask) · three at conversation start (how to use tools · Claude version notice · starting the cockpit) · three when you send a message (feature tips · reopening the cockpit · the start guide for a conversation that enters the product folder late) · one after a stage guide opens (keeping the stage record in step) · a notice when input is needed. |
| `bin/` | The scripts the automatic checks call, and the record tool (`ledger.sh`). |
| `tools/` | The checks. They run at the end of every turn. |
| `skills/` | The nine stage skills, the sign-in and pass skill, and the import skill that fills in records for a product you were already building. |
| `board/` | The cockpit screen. |
| `data/` | Tables the checks and screens read (glossary · word list · launch procedures and more). |
