# Isaac Save Recovery · Player guide

[Русская инструкция](README.md) · [Agent Skills](https://agentskills.io/specification) · [Report a problem](https://github.com/pashtetusss777/isaac-save-recovery/issues)

If Steam remembers a win but your post-it or challenge list is missing the checkmark, this skill can reconstruct it. Choose the slot and difficulty in your agent's chat using buttons or numbered replies. No Steam password, API key or game mod is required.

## 1. Install

Use a local agent with terminal access on the Windows PC running Steam, [Python 3.10+](https://www.python.org/downloads/windows/) and [Git](https://git-scm.com/download/win). A hosted sandbox cannot see the PC's saves. Run in PowerShell:

```powershell
git clone https://github.com/pashtetusss777/isaac-save-recovery.git "$HOME\isaac-save-recovery"
python -B "$HOME\isaac-save-recovery\install.py" all
```

Without Git, [download the ZIP](https://github.com/pashtetusss777/isaac-save-recovery/archive/refs/heads/main.zip), extract it, open PowerShell beside `install.py` and run `python -B install.py all`. Or replace `all` with one or more clients, e.g. `codex claude antigravity`. The installer only copies the skill. Open a new chat after installation.

| Client | Installer option | Invoke |
| --- | --- | --- |
| Codex CLI / IDE | `codex` | `$isaac-save-recovery` or `/skills` |
| Claude Code | `claude` | `/isaac-save-recovery` |
| Antigravity App / CLI / IDE | `antigravity` | `/isaac-save-recovery` in App and CLI; mention the skill by name in the IDE |
| OpenCode | `opencode` | `@isaac-save-recovery` |
| Cursor, Gemini CLI, GitHub Copilot | `cursor`, `gemini`, `copilot` | Ask the local agent to use `isaac-save-recovery` |

Codex, OpenCode, Cursor, Gemini CLI and Copilot share `~/.agents/skills/`. Claude Code uses `~/.claude/skills/`. Antigravity uses `~/.gemini/config/skills/`. Other Agent Skills clients can load a folder named `isaac-save-recovery` containing `SKILL.md`, `scripts/` and `agents/`.

To update, run `git -C "$HOME\isaac-save-recovery" pull --ff-only` and repeat the installation command. The installer refuses to overwrite manual edits or unmanaged copies. If you previously cloned into `~/.config/opencode/skills/isaac-save-recovery`, update that checkout too: OpenCode gives it priority.

## 2. Preview

Close the game and let Steam finish syncing. Invoke the skill as shown above, or send:

> Use isaac-save-recovery to show me missing marks and challenges. Preview only.

Choose your Steam profile, edition and slot. Check the displayed statistics, especially if you have multiple saves. The skill uses local Steam data **across all slots**. It cannot tell which save earned an achievement. A fresh slot may show a long list.

## 3. Restore

> Use isaac-save-recovery to restore my missing marks and challenges.

1. Select one slot. If the skill finds both Repentance+ and REPENTOGON files for it, it previews both. A manual file selection targets that file alone.
2. Choose **Marks**, **Challenges** or both. Select **Secrets** separately if you also want to import every compatible Steam unlock missing from the save.
3. Choose **Hard**, **Normal** or **Mixed**. In Mixed mode choose the wins you know were on Hard; the rest use Normal. Greedier requires its own reward. Existing Normal marks are preserved unless a difficulty-specific reward proves an upgrade.
4. Review the list and confirm. The script backs up the targeted files, checks the game is closed before writing and verifies the results. Keep the backup ID. If a file changes between preview and confirmation, preview again.
5. Launch Isaac and check character selection and the challenge menu. If Steam reports a Cloud conflict, check file dates and progress before choosing a copy. Keep a separate backup if unsure.

## 4. Undo

> Use isaac-save-recovery to undo my last restore. Backup ID: `paste the ID here`.

Select the same profile, edition, slot and file mode. The agent previews the rollback before asking for confirmation. The script refuses to replace newer progress, even if simply launching the game rewrote the file.

Backups are in `%USERPROFILE%\IsaacSaveBackups\<ID>\`. Each directory contains a manifest and the original files as `vanilla.dat`, `rgon.dat` or `manual.dat`. Keep them private. Never rename one edition's backup to replace a different edition.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| No Steam cache or wrong count | Connect Steam, open the game's achievements, finish syncing and retry. Check the profile count. |
| Missing slot | Check the edition and `SteamCloud` in the game's `options.ini`. Manual selection accepts a standard `persistentgamedata1.dat` filename, including the supported prefixes and slots 1–3. |
| Missing marks remain | Some rewards have multiple sources. The Left Hand does not prove a Judas win over ???. Tainted Heart and regular Tainted Greed wins lack dedicated rewards. |
| Unsupported save or checksum | Stop. Keep the original, check the edition and try a known good backup. Share the error and game version in an issue, never upload Steam data or your saves. |
| Agent cannot write | Use a local mode that allows writes (Build in OpenCode), allow the bundled script to run and review the preview again. |

## Optional: inspect from PowerShell

The agent uses these same commands. Each example below is read-only.

```powershell
Set-Location "$HOME\isaac-save-recovery"
python -B scripts/recover.py scan
python -B scripts/recover.py restore --profile 1 --edition plus --slot 1 --parts marks challenges --difficulty hard
python -B scripts/recover.py --help
```

`--profile` is a local index from `scan`. `--edition rep` selects Repentance, `plus` selects Repentance+. Use `--file` instead of edition and slot for a single file. `--steam` and `--games` override the Steam and My Games folders. No changes occur without a matching `--confirm` token from a preview.

The Python scripts read and write local files only. Your model provider can receive tool output such as progress counts, secret IDs, filenames you supply and the proposed changes. The skill never needs a Steam login.
