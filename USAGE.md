# Isaac Save Recovery · Player guide

[Русская инструкция](README.md) · [OpenCode skills](https://opencode.ai/docs/skills/) · [Report a problem](https://github.com/pashtetusss777/isaac-save-recovery/issues)

If Steam remembers a win but your post-it or challenge list is missing the checkmark, this OpenCode skill can reconstruct it. You choose the slot and difficulty inside the conversation. No Steam password, API key or game mod is required.

## 1. Install

Use Windows with Steam, [OpenCode](https://opencode.ai/), [Python 3.10+](https://www.python.org/downloads/windows/) and [Git](https://git-scm.com/download/win). Run in PowerShell:

```powershell
git clone https://github.com/pashtetusss777/isaac-save-recovery.git "$HOME\.config\opencode\skills\isaac-save-recovery"
```

Without Git, [download the ZIP](https://github.com/pashtetusss777/isaac-save-recovery/archive/refs/heads/main.zip) and extract the contents so `SKILL.md` sits directly inside `%USERPROFILE%\.config\opencode\skills\isaac-save-recovery\`, alongside `scripts`. In OpenCode, use `/reload` if needed.

## 2. Preview

Close the game and let Steam finish syncing. In OpenCode, send:

> @isaac-save-recovery Show me missing marks and challenges. Preview only.

Choose your Steam profile, edition and slot. Check the displayed statistics, especially if you have multiple saves. The skill uses local Steam data **across all slots**. It cannot tell which save earned an achievement. A fresh slot may show a long list.

## 3. Restore

> @isaac-save-recovery Restore my missing marks and challenges.

1. Select one slot. If the skill finds both Repentance+ and REPENTOGON files for it, it previews both. A manual file selection targets that file alone.
2. Choose **Marks**, **Challenges** or both. Select **Secrets** separately if you also want to import every compatible Steam unlock missing from the save.
3. Choose **Hard**, **Normal** or **Mixed**. In Mixed mode choose the wins you know were on Hard; the rest use Normal. Greedier requires its own reward. Existing Normal marks are preserved unless a difficulty-specific reward proves an upgrade.
4. Review the list and confirm. The script backs up the targeted files, checks the game is closed before writing and verifies the results. Keep the backup ID. If a file changes between preview and confirmation, preview again.
5. Launch Isaac and check character selection and the challenge menu. If Steam reports a Cloud conflict, check file dates and progress before choosing a copy. Keep a separate backup if unsure.

## 4. Undo

> @isaac-save-recovery Undo my last restore. Backup ID: `paste the ID here`.

Select the same profile, edition, slot and file mode. The agent previews the rollback before asking for confirmation. The script refuses to replace newer progress, even if simply launching the game rewrote the file.

Backups are in `%USERPROFILE%\IsaacSaveBackups\<ID>\`. Each directory contains a manifest and the original files as `vanilla.dat`, `rgon.dat` or `manual.dat`. Keep them private. Never rename one edition's backup to replace a different edition.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| No Steam cache or wrong count | Connect Steam, open the game's achievements, finish syncing and retry. Check the profile count. |
| Missing slot | Check the edition and `SteamCloud` in the game's `options.ini`. Manual selection accepts a standard `persistentgamedata1.dat` filename, including the supported prefixes and slots 1–3. |
| Missing marks remain | Some rewards have multiple sources. The Left Hand does not prove a Judas win over ???. Tainted Heart and regular Tainted Greed wins lack dedicated rewards. |
| Unsupported save or checksum | Stop. Keep the original, check the edition and try a known good backup. Share the error and game version in an issue, never upload Steam data or your saves. |
| Agent cannot write | Select the Build agent, allow the bundled script to run and review the preview again. |

## Optional: inspect from PowerShell

The agent uses these same commands. Each example below is read-only.

```powershell
Set-Location "$HOME\.config\opencode\skills\isaac-save-recovery"
python -B scripts/recover.py scan
python -B scripts/recover.py restore --profile 1 --edition plus --slot 1 --parts marks challenges --difficulty hard
python -B scripts/recover.py --help
```

`--profile` is a local index from `scan`. `--edition rep` selects Repentance, `plus` selects Repentance+. Use `--file` instead of edition and slot for a single file. `--steam` and `--games` override the Steam and My Games folders. No changes occur without a matching `--confirm` token from a preview.

The Python scripts read and write local files only. Your OpenCode provider can receive tool output such as progress counts, secret IDs, filenames you supply and the proposed changes. The skill never needs a Steam login.
