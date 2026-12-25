<div align="center">

# Isaac Save Recovery

**Верни пропавшие метки и зачёркнутые испытания по достижениям Steam.**

[![Tests](https://github.com/pashtetusss777/isaac-save-recovery/actions/workflows/tests.yml/badge.svg)](https://github.com/pashtetusss777/isaac-save-recovery/actions/workflows/tests.yml)
![Windows](https://img.shields.io/badge/Windows-Steam-2563eb?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.10%2B-3670a0?style=flat-square)
[![OpenCode](https://img.shields.io/badge/OpenCode-Skill-262626?style=flat-square)](https://opencode.ai/docs/skills/)

**Repentance · Repentance+ · REPENTOGON**

[Установка](#установка) · [Первый запуск](#первый-запуск) · [Откат](#откат) · [English guide](USAGE.md) · [Сообщить об ошибке](https://github.com/pashtetusss777/isaac-save-recovery/issues)

</div>

В Steam открыт **Cry Baby**, а на листке Исаака пропала метка Мега Сатаны? Скилл сравнит достижения с выбранным сохранением и покажет, какие победы можно подтвердить. Выбор слота, сложности и подтверждение проходят прямо в чате OpenCode.

| Что проверяем | Что можно вернуть |
| :--- | :--- |
| **34 персонажа · 408 позиций** | Пропущенные метки боссов, Boss Rush, Greed и Greedier, если их подтверждает награда |
| **45 испытаний** | Зачёркивание пройденных челленджей, включая скрытый DELETE THIS |
| **Секреты** | По отдельному запросу — совместимые с версией игры открытия из Steam |

> [!IMPORTANT]
> Достижения Steam общие для всех трёх слотов. Если ты играл на нескольких сейвах, проверь список особенно внимательно. Изменения применяются только после подтверждения.

## Установка

Понадобятся Windows, Steam, [OpenCode](https://opencode.ai/), [Python 3.10+](https://www.python.org/downloads/windows/) и [Git](https://git-scm.com/download/win). Дополнительные библиотеки Python не нужны.

Скопируй команду в **PowerShell**:

```powershell
git clone https://github.com/pashtetusss777/isaac-save-recovery.git "$HOME\.config\opencode\skills\isaac-save-recovery"
```

<details>
<summary><b>Установить без Git</b></summary>

1. [Скачай ZIP](https://github.com/pashtetusss777/isaac-save-recovery/archive/refs/heads/main.zip).
2. Нажми `Win + R`, введи `%USERPROFILE%\.config\opencode\skills` и открой папку. Создай её, если она отсутствует.
3. Распакуй туда папку проекта и переименуй её в `isaac-save-recovery`.
4. Проверь путь: `isaac-save-recovery\SKILL.md`. Рядом с ним должна лежать папка `scripts`.

</details>

Если скилл пока не появился в OpenCode, введи `/reload`.

## Первый запуск

Закрой игру и дождись завершения синхронизации Steam. Для первой проверки отправь в OpenCode:

```text
@isaac-save-recovery Проверь мои сохранения. Только покажи, чего не хватает.
```

Когда будешь готов восстановить прогресс, выбери агента **Build** и отправь:

```text
@isaac-save-recovery Восстанови пропущенные метки и пройденные челленджи.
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
@isaac-save-recovery Откати восстановление по ID копии: <ID>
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
git -C "$HOME\.config\opencode\skills\isaac-save-recovery" pull --ff-only
```

</details>

**Справка:** [Метки](https://bindingofisaacrebirth.wiki.gg/wiki/Completion_Marks) · [Испытания](https://bindingofisaacrebirth.wiki.gg/wiki/Challenges) · [Достижения](https://bindingofisaacrebirth.wiki.gg/wiki/Achievements) · [REPENTOGON EventCounter](https://repentogon.com/enums/EventCounter.html) · [Формат контрольной суммы](https://github.com/jamesthejellyfish/isaac-save-edit-script)

Независимый проект сообщества. Не связан с разработчиками The Binding of Isaac, Valve или OpenCode.
