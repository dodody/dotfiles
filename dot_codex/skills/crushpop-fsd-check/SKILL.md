---
name: crushpop-fsd-check
description: Personal extended version of the repository's fsd-check skill; use this one instead of fsd-check. Check code in crushpop-chatbot-web against docs/PATTERNS.md — role separation (UI, Controller, Context, Service, API), FSD layer and segment placement, the core and core-react boundary, service and site branching, direct API calls instead of BFF, semantic markup and component splitting, Tailwind global tokens, and string reuse. Use it when the user asks to review or check structure, role separation, FSD, folder placement, or patterns ("역할 분리 체크", "FSD 체크", "구조 리뷰", "패턴 체크", "어디에 둬야 해?"), before opening a PR for changes under src/, and when deciding where new code should live.
---

# crushpop-fsd-check

Personal extension of `.claude/skills/fsd-check` in crushpop-chatbot-web. It adds changed-file ESLint checks and the core boundary, service and site branching, and injected-default checks. The scan script still runs from the repository (`.claude/skills/fsd-check/scripts/scan.mjs`).

The rules live in `docs/PATTERNS.md`. This skill is the procedure for applying them: it does not restate them, so read that file first and treat it as the only source of rules. If this file and `docs/PATTERNS.md` ever disagree, `docs/PATTERNS.md` wins.

There are two modes. Pick by what the user asked.

- **Review**: check code that already exists (the default: the current changes).
- **Placement**: decide where code that is about to be written should go.

## Review

### 1. Decide the scope

Default to the lines changed on the current branch plus uncommitted work. The rules apply to new and modified code only, and a whole-repository audit buries the user in old violations they did not ask about. Widen the scope only when the user names files, a folder, or asks for a full audit.

### 2. Collect mechanical candidates

```bash
node .claude/skills/fsd-check/scripts/scan.mjs
```

Pass `--base <ref>` when the user names a base branch or commit. Without it the script compares against the merge base with `origin/development`, then `origin/main`.

The script reads added lines only and prints `[rule] file:line  text`:

| Tag            | What it found                                                    |
| -------------- | ---------------------------------------------------------------- |
| `layer-upward` | Import from a higher layer                                       |
| `cross-slice`  | Import from another slice in the same layer                      |
| `role-folder`  | New file under a `controller/`, `service/`, or `context/` folder |
| `bff`          | New `src/app/api/**/route.ts`, or a new `/api/` path string      |
| `ui-query`     | Query or mutation hook called inside `ui/`                       |
| `style`        | Arbitrary color or font value in a class or inline style         |
| `strings`      | A `messages/` catalog changed                                    |

These are candidates. Open each one and decide. Common false positives: a `/api/` string that is a backend path passed to `directBackend` rather than a BFF route, a `style` hit that is an API-provided or brand-fixed color, a `cross-slice` import that is type-only.

Then run ESLint on the changed source files only. It checks what the script does not: the layer zones including `core` and `core-react` (`import/no-restricted-paths`), and service, site, and domain name comparisons (`local/no-service-branching`).

```bash
BASE=$(git merge-base HEAD origin/development)
FILES=$( { git diff --name-only --diff-filter=ACMR "$BASE" -- 'src/**/*.ts' 'src/**/*.tsx'; git ls-files --others --exclude-standard -- 'src/**/*.ts' 'src/**/*.tsx'; } | sort -u)
[ -n "$FILES" ] && pnpm exec eslint $FILES
```

Use the same `--base` ref as the script when the user named one. Do not run `pnpm lint` or `eslint .`: the repository has existing errors, and a full run is not what the user asked for. ESLint reports whole files, so a hit on a line the change did not touch goes under "Existing". `local/no-service-branching` is a warning, not an error, but a new hit is still a violation.

### 3. Read the changed files for what a script cannot see

Read each changed file under `src/` (the diff is enough for large files) and check the judgment rules in `docs/PATTERNS.md` sections 1.1, 1.2, and 3:

- **core and core-react** (1.1): a file under `src/core` or `src/core-react` that imports app code (`@/…`), Next, `next-intl`, or a package outside the allowed list, or that reads environment variables, browser storage, or cookies. `core` importing `core-react`. App code that should have been passed in as a factory argument but is reached some other way. In the app file that creates the instance, a dependency read at import time instead of when used.
- **Injected dependencies** (1.1): a parameter that receives a runtime, port, or app implementation (for example `runtime: ConversationRuntime`) with a default value. The default silently picks one implementation: a caller that forgets the argument gets the general one with no type error, as `useSendMessage(runtime = memberConversationRuntime)` would on the trial chat screen. It should be a required argument.
- **Services and sites** (1.2): a site resolved again from `window.location`, `host`, or `x-forwarded-host` instead of the entry points. A `Site` object passed as a prop from a server component, or serialized or spread whole. Service name comparisons that ESLint misses: `MAP[serviceId]` lookups, names held in a constant or `Set`, `resolveServiceId(host)` calls, `serviceId` parameters on Service functions, and strings inside inline scripts. A new service-specific component placed in a folder named after a service instead of `features/<feature>/`.

- **UI**: payload assembly, validation, limit calculation, or multi-state branching inside a component. Non-semantic markup (`div` with `onClick`, missing headings, lists built from `div`). A page component that renders several sections inline instead of composing section components.
- **Controller**: rules calculated inline instead of through a Service. One hook covering several screen areas.
- **Context**: server data copied into state. State and actions in one context. Used for state that spans pages.
- **Service / lib**: dependence on React, the network, a store, or `window`. A new Service without a test next to it.
- **Placement**: code in a lower layer with a single caller, or page-specific code in `shared`/`entities`.
- **API**: the integration goes through a BFF route when a direct call was possible.
- **Strings**: a new key where an existing one (start with `common.json`) has the same meaning and context. For `strings` hits, state whether the Sheet sync is done, pending, or not yet due under the i18n rules in `AGENTS.md`.

### 4. Separate new violations from old ones

A finding belongs in the main list only if the changed lines introduce it. If the surrounding, untouched code already had the problem, list it under "Existing" and leave it alone: `docs/PATTERNS.md` section 7 says to report existing violations, not fix them.

### 5. Report

Report only. Do not edit code unless the user asks for fixes. Write the report in the user's language, in this shape:

```
## fsd-check: <scope, e.g. "12 changed files vs origin/development">

### Violations (N)
- `path/to/file.tsx:42` — <rule in a few words>. <what is wrong>. → <where it should go or what to use>

### Needs your decision (N)
- `path:line` — <what is ambiguous and the two options>

### Existing, not introduced by this change (N)
- `path:line` — <rule>

### Passed
<one line listing the rule groups that were checked and clean>
```

Omit empty sections except "Passed". Order violations by how much they affect structure: layer, core boundary, and BFF first, then service and site branching and injected dependencies, then role separation, then markup, style, and strings. Give every finding a file and line so the user can jump to it, and say where the code should go instead of only that it is wrong.

## Placement

Use this when the user asks where something should live, or before writing a new slice, hook, context, or API integration.

1. Find the nearest existing implementation of the same kind and follow it. `docs/PATTERNS.md` says the nearest existing code wins over the document.
2. Choose the layer with section 5 (placement decision order) and the segment with the section 2 table.
3. Answer with concrete paths, one line of reasoning each:

```
- `src/features/<slice>/model/use<Name>.ts` — Controller: combines the query and the like Service
- `src/features/<slice>/model/<name>Service.ts` (+ `.test.ts`) — pure state transition
- `src/features/<slice>/ui/<Name>.tsx` — renders the controller result
- `src/features/<slice>/index.ts` — exports the hook and the component
```

4. Stop conditions. `docs/PATTERNS.md` requires stopping and notifying the user, not working around the problem, when:
   - the integration needs a new `src/app/api/**` route, has to use an existing BFF route, or cannot be done as a direct call. Say which API, why a BFF seems necessary, and whether a direct-call alternative exists.
   - a needed color or text style is not defined in `src/shared/styles`.
   - a new string is needed. New strings need the user's approval under `AGENTS.md`.
