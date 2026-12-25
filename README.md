<div align="center">

# Isaac Save Recovery

**Верни пропавшие метки и зачёркнутые испытания по достижениям Steam.**

[![Tests](https://github.com/pashtetusss777/isaac-save-recovery/actions/workflows/tests.yml/badge.svg)](https://github.com/pashtetusss777/isaac-save-recovery/actions/workflows/tests.yml)
![Windows](https://img.shields.io/badge/Windows-Steam-2563eb?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.10%2B-3670a0?style=flat-square)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-SKILL.md-262626?style=flat-square)](https://agentskills.io/)

**Repentance · Repentance+ · REPENTOGON**

Codex · Claude Code · Antigravity · OpenCode · Cursor · Gemini CLI · GitHub Copilot

[Установка через агента](#инструкция-для-ai-агентов) · [Вручную](#установка) · [Первый запуск](#первый-запуск) · [Откат](#откат) · [English guide](USAGE.md) · [Сообщить об ошибке](https://github.com/pashtetusss777/isaac-save-recovery/issues)

</div>

В Steam открыт **Cry Baby**, а на листке Исаака пропала метка Мега Сатаны? Скилл сравнит достижения с выбранным сохранением и покажет, какие победы можно подтвердить. Выбор слота, сложности и подтверждение проходят прямо в чате твоего агента.

| Что проверяем | Что можно вернуть |
| :--- | :--- |
| **34 персонажа · 408 позиций** | Пропущенные метки боссов, Boss Rush, Greed и Greedier, если их подтверждает награда |
| **45 испытаний** | Зачёркивание пройденных челленджей, включая скрытый DELETE THIS |
| **Секреты** | По отдельному запросу — совместимые с версией игры открытия из Steam |

> [!IMPORTANT]
> Достижения Steam общие для всех трёх слотов. Если ты играл на нескольких сейвах, проверь список особенно внимательно. Изменения применяются только после подтверждения.

## Инструкция для AI-агентов

**Игроку:** открой локального агента на компьютере с игрой и отправь ему этот запрос целиком:

```text
Установи isaac-save-recovery для агента, в котором мы сейчас общаемся.
Прочитай раздел «Инструкция для AI-агентов» в README:
https://github.com/pashtetusss777/isaac-save-recovery#инструкция-для-ai-агентов
Проверь установку и покажи, как вызвать скилл. Сейвы пока не открывай.
```

**Агенту:** выполняй только тот этап, который запросил игрок. Если в чате нет кнопок, предложи нумерованный список и дождись ответа.

### 1. Установка и проверка

1. Проверь, что терминал работает локально в Windows и доступен Python 3.10+ (`python --version` или `py -3 --version`). Определи клиент по текущей сессии. Если это невозможно, уточни у игрока.
2. Возьми параметр клиента из [таблицы установки](#установка). Используй `all` только по прямой просьбе. Предупреди, если выбранную папку читают несколько клиентов.
3. Если скилл уже установлен, перейди к шагу 5. Для новой установки выполни только строку `git clone` из [раздела установки](#установка) или распакуй ZIP. Если каталог занят, проверь `git remote get-url origin` и `git status --short` в нём. Не перезаписывай чужие файлы и локальные правки.
4. В корне проверенного репозитория запусти `python -B install.py codex`, заменив `codex` на выбранный параметр. При ошибке остановись и объясни причину.
5. В папке, которую вывел установщик, проверь наличие `SKILL.md` и выполни `python -B scripts/recover.py --help`. В справке должны быть `scan`, `restore`, `undo`. Если клиент позволяет, проверь наличие `isaac-save-recovery` в его списке скиллов.
6. Сообщи путь установки, результат проверки и команду вызова для этого клиента. **Если просили только установку, остановись здесь.**

### 2. Проверка и восстановление по запросу игрока

Прочитай [SKILL.md](SKILL.md) и запускай `scripts/recover.py` из папки скилла. После `scan` предложи выбрать профиль, версию и один слот. Покажи, какие файлы относятся к слоту. Уточни, что восстановить и на какой сложности.

- **Только проверка:** покажи результат `restore` без `--confirm` и остановись.
- **Восстановление или откат:** сначала покажи изменения для выбранного слота. Попроси закрыть игру и дождаться синхронизации Steam. Только после явного подтверждения повтори ту же команду с `--confirm` и токеном из этого просмотра. Если выбор или файлы изменились, начни с нового просмотра.
- **После записи:** проверь статус `verified`, сообщи итоговые значения, ID резервной копии и способ [отката](#откат). Не отправляй сейвы и кэш Steam во внешние сервисы.

## Установка

Понадобятся Windows, Steam, [Python 3.10+](https://www.python.org/downloads/windows/) и локальный агент с доступом к терминалу. Запускай его на компьютере с игрой: удалённая среда без доступа к файлам Windows не увидит сохранения.

С [Git](https://git-scm.com/download/win) выполни в **PowerShell**:

```powershell
git clone https://github.com/pashtetusss777/isaac-save-recovery.git "$HOME\isaac-save-recovery"
python -B "$HOME\isaac-save-recovery\install.py" all
```

`all` устанавливает скилл для всех перечисленных клиентов. Чтобы выбрать конкретные папки, замени `all` на нужные имена, например `codex claude antigravity`. Самих агентов установщик не скачивает. Настройки и сохранения остаются без изменений.

| Агент | Параметр установки | Как вызвать в чате |
| --- | --- | --- |
| [Codex CLI / IDE](https://developers.openai.com/codex/build-skills/) | `codex` | `$isaac-save-recovery` или меню `/skills` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `claude` | `/isaac-save-recovery` |
| [Google Antigravity](https://antigravity.google/docs/skills/) | `antigravity` | `/isaac-save-recovery` в App и CLI; в IDE упомяни скилл по имени |
| [OpenCode](https://opencode.ai/docs/skills/) | `opencode` | `@isaac-save-recovery` |
| [Cursor](https://cursor.com/docs/context/skills) | `cursor` | Попроси использовать `isaac-save-recovery` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `gemini` | `/skills list`, затем запрос по имени |
| [GitHub Copilot](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) | `copilot` | Попроси локального агента использовать `isaac-save-recovery` |

<details>
<summary><b>Установить без Git</b></summary>

1. [Скачай ZIP](https://github.com/pashtetusss777/isaac-save-recovery/archive/refs/heads/main.zip) и распакуй его.
2. Открой PowerShell в папке с `install.py`.
3. Выполни `python -B install.py all`. Если команда `python` недоступна, попробуй `py -3 -B install.py all`.

</details>

<details>
<summary><b>Куда устанавливается скилл и как подключить другой агент</b></summary>

| Папка в профиле Windows | Кто её читает |
| --- | --- |
| `~/.agents/skills/isaac-save-recovery/` | Codex, OpenCode, Cursor, Gemini CLI, Copilot, Antigravity App и CLI |
| `~/.claude/skills/isaac-save-recovery/` | Claude Code |
| `~/.gemini/config/skills/isaac-save-recovery/` | Antigravity App, CLI и отдельная IDE |

Клиенты с общей папкой увидят одну и ту же установку. Для другого клиента с поддержкой [Agent Skills](https://agentskills.io/specification) скопируй `SKILL.md`, `scripts/` и `agents/` в его папку навыков под именем `isaac-save-recovery`. В старых версиях Antigravity IDE может использоваться `~/.gemini/antigravity/skills/`.

Если ты уже установил предыдущую версию в папку OpenCode, обнови и её: `git -C "$HOME\.config\opencode\skills\isaac-save-recovery" pull --ff-only`. Эта папка имеет приоритет над общей.

</details>

Открой новый чат. В OpenCode можно также ввести `/reload`.

## Первый запуск

Закрой игру и дождись завершения синхронизации Steam. Вызови скилл из таблицы выше или напиши в чат:

```text
Используй isaac-save-recovery. Проверь мои сохранения и покажи, чего не хватает. Ничего не меняй.
```

Когда будешь готов, выбери режим с разрешением на запись (в OpenCode — **Build**) и отправь:

```text
Используй isaac-save-recovery. Восстанови пропущенные метки и пройденные челленджи.
```

1. **Выбери сейв.** Сверь версию игры, номер слота и число меток. Если на компьютере несколько профилей Steam, сначала выбери свой.
2. **Укажи, что вернуть.** Метки, испытания и секреты выбираются отдельно. Если предметы уже открыты, достаточно первых двух пунктов.
3. **Выбери сложность.** Для смешанного прохождения отметь победы на Hard. Остальные пропущенные метки будут обычными. Для Greedier нужна его собственная награда.
4. **Проверь список.** Если у слота есть файлы Repentance+ и REPENTOGON, в отчёте будут оба. При ручном выборе файла изменится только он.
5. **Подтверди запись.** Скрипт сделает копию, запишет изменения и перечитает файлы для проверки. Сохрани ID копии из ответа агента.

<details>
<summary><b>Пример предварительного просмотра</b></summary>

```text
Repentance+  /  Слот 2  /  Локальное сохранение

Метки        48 → 50     +2
Испытания     7 →  8     +1
Секреты                 без изменений

+ Исаак      Мега Сатана    Hard     Cry Baby
+ Каин       Ultra Greed    Greed    Evil Eye
+ № 9        Demo Man                Chaos Card

  [Создать копию и применить]   [Подробнее]   [Отмена]
```

Числа в примере условные. Если клиент не поддерживает кнопки, агент предложит выбрать номер в чате.

</details>

> [!TIP]
> После восстановления открой выбор персонажа и меню Challenges. Если Steam покажет конфликт облачных копий, сначала сравни даты файлов. Выбор старой облачной копии может отменить восстановление.

## Откат

Резервные копии лежат в `%USERPROFILE%\IsaacSaveBackups\<ID>\`. Чтобы вернуть исходное состояние, укажи ID из отчёта:

```text
Используй isaac-save-recovery. Откати восстановление по ID копии: <ID>
```

Выбери тот же слот и способ выбора файла. Если после восстановления игра уже перезаписала сейв, автоматический откат остановится, чтобы сохранить новый прогресс. Исходные копии останутся в папке.

## Что важно знать

- **Сложность.** Большинство достижений не различает Normal и Hard. Существующие обычные метки сохраняются, кроме случаев, когда награда прямо подтверждает более высокую сложность.
- **Неоднозначные победы.** The Left Hand можно получить за Ультра Гордыню. Поэтому скилл не засчитает по ней победу над ??? за Иуду. У порченных персонажей нет отдельных наград за сердце и обычный Greed.
- **Данные.** Скрипты работают локально и не меняют достижения в Steam. Пароль и API-ключ Steam не нужны. Провайдер модели может видеть вывод инструментов: счётчики, ID наград и список предложенных изменений. Не прикладывай сейвы или файлы Steam к публичным обращениям.
- **Совместимость.** Поддерживаются известные форматы `ISAACNGSAVE09R` и `ISAACNGSAVE10R` для Repentance и Repentance+. Неизвестная структура или неверная контрольная сумма останавливают запись. Бестиарий, серии побед, статистика и предметы в коллекции остаются без изменений.

## Как это работает

```mermaid
flowchart LR
    S["Кэш Steam"] --> P["Сверка наград"]
    F["Выбранный слот"] --> P
    P --> V["Просмотр в чате"]
    V -->|Подтвердить| B["Резервная копия"]
    B --> W["Запись и проверка"]
    V -->|Отмена| X["Без изменений"]
```

<details>
<summary><b>Файлы проекта и тесты</b></summary>

| Файл | Назначение |
| --- | --- |
| [`SKILL.md`](SKILL.md) | Диалог с игроком и правила подтверждения |
| [`install.py`](install.py) | Установка и обновление скилла в папках агентов |
| [`agents/openai.yaml`](agents/openai.yaml) | Название, описание и пример запроса в Codex |
| [`scripts/steam.py`](scripts/steam.py) | Профили Steam, кэш достижений и поиск слотов |
| [`scripts/rewards.py`](scripts/rewards.py) | Соответствие наград, меток и испытаний |
| [`scripts/isaac.py`](scripts/isaac.py) | Чтение сейва, расчёт изменений и контрольной суммы |
| [`scripts/recover.py`](scripts/recover.py) | Команды `scan`, `restore`, `undo`, резервные копии и проверка записи |

Тесты используют искусственные данные и временные папки. Запуск из корня проекта:

```powershell
python -B -m unittest discover -s tests -v
```

Обновление при установке через Git:

```powershell
git -C "$HOME\isaac-save-recovery" pull --ff-only
python -B "$HOME\isaac-save-recovery\install.py" all
```

Для выборочной установки повтори исходный список агентов вместо `all`. Установщик остановится, если найдёт изменённую вручную или чужую копию. Копию из `git clone` обновляй через `git pull --ff-only` в её папке.

</details>

**Справка:** [Метки](https://bindingofisaacrebirth.wiki.gg/wiki/Completion_Marks) · [Испытания](https://bindingofisaacrebirth.wiki.gg/wiki/Challenges) · [Достижения](https://bindingofisaacrebirth.wiki.gg/wiki/Achievements) · [REPENTOGON EventCounter](https://repentogon.com/enums/EventCounter.html) · [Формат контрольной суммы](https://github.com/jamesthejellyfish/isaac-save-edit-script)

Независимый проект сообщества. Не связан с разработчиками The Binding of Isaac, Valve или OpenCode.
