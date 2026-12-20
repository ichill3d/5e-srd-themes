# How to write a setting

A setting changes what players read, never what the game calculates. It is an **overlay**: JSON files that hold only the changed text. The app lays them over the English SRD in `source/2024/en/`.

Input: `2024/<key>/theme.json` (the brief), `locked-terms.json` and `source/2024/en/`. Never edit `source/`.

## Order of work

1. **Brief.** `theme.json` is filled in and approved by the user.
2. **Glossary, part 1.** Classes, subclasses, species, magic schools and 30 sample spells. **Stop for review.**
3. **Glossary, part 2.** Every other renamed record except monsters. **Stop for review.**
4. **Prose**, one file at a time: Equipment, Spells, Features, Traits, Subclasses, Feats, Magic-Items, Poisons, then the small files.
5. **Monsters** last, names included.
6. **Check** each file before starting the next (see the checklist).

Write no descriptions before the glossary is approved: descriptions mention other records by name.

## theme.json

The app reads only `key`, `label`, `version` and `langs`. The rest steers the writing:

| Key | Use it for |
|---|---|
| `description`, `tone` | The world and its voice |
| `naming` | The sound of every new name. `good` and `bad` show the style, they aren't names to reuse |
| `magic_is`, `power_sources` | Where power comes from, per class. Use it for classes, subclasses and features |
| `magic_schools` | What spells of each school look like |
| `gods_are` | Deities, holy items and divine wording |
| `species` | Species, subspecies and traits |
| `weapons`, `items` | Equipment, Magic-Items and Poisons |
| `creatures` | Monsters, summons and spells that name a creature type |
| `damage_looks` | Imagery only. The damage type keeps its name |
| `rename_classes` | Whether classes get new names |
| `avoid` | Never use these |

Every setting has the same keys. Keep values to one line, except `description`.

## Which files change

| Group | Change | Files |
|---|---|---|
| Rename and rewrite | Name and description | Spells, Equipment, Magic-Items, Features, Traits, Subclasses, Feats, Poisons |
| Rename, light text | Name, short text | Classes, Species, Subspecies, Backgrounds, Languages, Magic-Schools, Equipment-Categories, Proficiencies, Levels |
| Last | Name, trait and action names, text | Monsters |
| Never | Nothing, no overlay file | Ability-Scores, Alignments, Conditions, Damage-Types, Skills, Weapon-Properties, Weapon-Mastery-Properties |

## glossary.json

One flat object. The key is the last two parts of the record's `url`, the value is the new name:

```json
{
  "classes/wizard": "New class name",
  "spells/fireball": "New spell name"
}
```

- **Only renamed records.** Rope or a torch can keep its name: leave it out.
- **No collisions.** Two records of one file with different SRD names need different new names. The app looks names up by text. Also avoid the SRD name of any other record in that file.
- **Same SRD name, same new name.** Within a file (Evasion is a feature of two classes) and across files when it is the same thing (an item and its proficiency, a spell and the trait that grants it). The Shield spell and the Shield item are different things.
- **`fixed_names`** in `locked-terms.json` are never renamed. Neither are Proficiencies that start with `Skill: ` or `Saving Throw: `.
- **Keep prefixes that group records**, such as `Draconic Ancestor: …`. Rename both halves consistently.
- **Levels are not in the glossary.** Their names follow from the class or a short form of the subclass, as in the source (`Barbarian 1`, `Berserker 3`). Use one short form per subclass.
- **Names without a record keep their SRD name:** Focus Points, Sorcery Points, Flurry of Blows, Turn Undead, the Metamagic options and the like. `names_without_record` in `locked-terms.json` lists the common ones. The app takes many of them from its own config, not from these files.
- Follow `rename_classes` in `theme.json`. If it is `false`, classes keep their SRD names.

## Overlay files

Path: `2024/<key>/en/5e-SRD-<Name>.json`, with the same file name as in `source/`. An array of records, each with `index` and only the changed text:

```json
[
  {
    "index": "fireball",
    "name": "New spell name",
    "description": "The whole reworded text…",
    "higher_level": "The whole reworded text…"
  }
]
```

- **Same layout as the source.** Same field names and nesting, no new fields. UTF-8, two-space indent.
- **Leave out what doesn't change**, whole records included. The app then shows the SRD text.
- **Don't rewrite links.** In `{index, name, url}` the app fills in the name from the linked record's own overlay.
- **Lists of objects match by position.** Give every item, in the source order, even those that don't change. With a different count the app ignores the list.
- **Lists of paragraphs are replaced whole** (`desc` in Magic-Items). Keep the same number of paragraphs.
- **Subclass features** stand in Subclasses and again in Features. Use the same name in both, and the same text where the source texts are the same.
- **Monster actions** are referred to by name. If you rename an action, change every `action_name` and mention in that record too.

## Writing the text

**Change** the imagery: what it looks like, what it is made of, where it comes from.

**Keep** every rule:

- All numbers, dice, distances, times and costs, also those written as words ("twice", "half").
- Every locked term, with its capital letter. "Fire damage" stays "Fire damage", even from a plasma burner.
- Every condition, exception and choice, in the same order. Add no new effect, not even as flavor.
- Markdown: bold labels, tables, lists and line breaks.

**Style**

- Follow `tone` and `avoid` in `theme.json`.
- Keep the SRD's plain rules voice. One touch of setting per paragraph is enough.
- Stay near the source length, at most half as long again.
- Use the glossary name for every record you mention, exactly as written there.
- No terms, names or places from published games, books or films.

**Words with two meanings.** Darkness, Darkvision, Light, Resistance and Slow are spells *and* locked terms. Darkness and Versatile are also traits, and Acid is also an item. Celestial is a language *and* a creature type. The record may be renamed, but the rules term stays: the Light spell changes, the Light weapon property doesn't. Read the sentence before replacing a name.

## Checklist for each file

- [ ] Valid JSON, and every `index` exists in the source file.
- [ ] No changed value in any of the locked `fields`.
- [ ] Every name equals its glossary entry, with no collisions.
- [ ] Numbers, dice and locked terms match the source text, record by record.
- [ ] No old name left in the text where the glossary has a new one.
- [ ] Object lists have the same length as in the source.

Run the checker after each file. Fix every problem, and read every warning:

```
python tools/check.py <key>
```

**When a later part of the glossary is approved**, put the new names into the files already written. Class texts, for example, mention spells and items. The checker lists every old name that is left.
