#!/usr/bin/env bash
# Install or update the TeachSkills skills for Claude Code (macOS, Linux, Git Bash).
#
#   bash install.sh [--private-dir DIR] [--skills-dir DIR] [--force] [SKILL ...]
#
# For every skill in skills/ (a folder with a SKILL.md), or only the ones named:
#   1. replaces the installed copy in the Claude Code skills folder with a fresh copy
#      (without the developer files DESIGN.md and evals/, and without Python caches), plus
#      the shared code listed in its shared.txt;
#   2. creates your private files from the skill's templates in feedback/ if they are
#      missing (it never overwrites them);
#   3. writes local-config.json into the installed copy, with the paths to your private
#      files and to this repository.
# Last, it checks that the skills' Python scripts can run: with uv, or else with a Python 3.9+
# that has the packages the scripts declare. It only reports; it installs no packages.
# Nothing is written into the repository. Run it again after every update of the repository.
#
#   --private-dir DIR  your private folder for preferences and feedback logs. Default: the
#                      folder recorded at the last install of any TeachSkills skill, else
#                      ~/.claude/teachskills.
#   --skills-dir DIR   where Claude Code looks for personal skills. Default: ~/.claude/skills.
#   --force            replace an installed skill of the same name that was not installed
#                      from TeachSkills.
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
marker="TeachSkills"
skills_dir="$HOME/.claude/skills"
private_dir=""
force=0
only=()

while [ $# -gt 0 ]; do
  case "$1" in
    --private-dir) private_dir="${2:?--private-dir needs a folder}"; shift 2 ;;
    --skills-dir) skills_dir="${2:?--skills-dir needs a folder}"; shift 2 ;;
    --force) force=1; shift ;;
    -h|--help) awk 'NR > 1 && /^#/ { sub(/^# ?/, ""); print; next } NR > 1 { exit }' "$0"; exit 0 ;;
    -*) echo "unknown option: $1 (see --help)" >&2; exit 2 ;;
    *) only+=("$1"); shift ;;
  esac
done

# Paths as the skill's Python sees them (C:/Users/... under Git Bash on Windows).
native() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s' "$1"; fi; }
# Back to a path this shell can use.
posix() { if command -v cygpath >/dev/null 2>&1; then cygpath -u "$1"; else printf '%s' "$1"; fi; }
absolute() { mkdir -p "$1" && (cd "$1" && pwd); }
json_escape() { printf '%s' "$1" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g'; }
json_string() { if [ -n "$1" ]; then printf '"%s"' "$(json_escape "$1")"; else printf 'null'; fi; }
# The string value of a top-level key in a local-config.json (one key per line, as written here
# or by install.ps1).
json_get() {
  [ -f "$1" ] || return 0
  sed -n "s/^[[:space:]]*\"$2\":[[:space:]]*\"\(.*\)\",\{0,1\}[[:space:]]*\$/\1/p" "$1" | head -n 1 |
    sed -e 's/\\"/"/g' -e 's/\\\\/\\/g'
}
is_ours() { [ "$(json_get "$1/local-config.json" installed_by)" = "$marker" ]; }

skill_version() {
  local v=""
  [ -f "$1/CHANGELOG.md" ] && v="$(sed -n 's/^##[[:space:]]*\[\{0,1\}\([0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*\).*/\1/p' "$1/CHANGELOG.md" | head -n 1)"
  printf '%s' "${v:-unknown}"
}

repo_commit() {
  command -v git >/dev/null 2>&1 || return 0
  local c
  c="$(git -C "$repo" rev-parse --short HEAD 2>/dev/null)" || return 0
  [ -n "$(git -C "$repo" status --porcelain 2>/dev/null)" ] && c="$c+uncommitted"
  printf '%s' "$c"
}

# The packages the given skill folders' Python scripts declare in their '# /// script' blocks
# (PEP 723), lower-cased, space-separated.
script_packages() {
  local dir
  for dir in "$@"; do
    find "$dir" -type f -name '*.py'
  done | while IFS= read -r file; do
    awk '/^# \/\/\/ script[[:space:]]*$/ { inside = 1; next }
         /^# \/\/\/[[:space:]]*$/ { inside = 0 }
         inside { print }' "$file" | tr -d '\r' | tr '\n' ' ' |
      sed -n 's/.*dependencies[[:space:]]*=[[:space:]]*\[\([^]]*\)\].*/\1/p' |
      { grep -o '"[^"]*"' || true; } | tr -d '"' |
      sed 's/^\([A-Za-z0-9][A-Za-z0-9._-]*\).*/\1/' | tr '[:upper:]' '[:lower:]'
  done | sort -u | tr '\n' ' '
}

# Prints a Python's version, then which of the packages given as arguments it lacks.
probe="import sys,importlib.metadata as m;h={(d.metadata['Name'] or '').lower().replace('_','-').replace('.','-') for d in m.distributions()};print('%d.%d'%sys.version_info[:2]);print(' '.join(n for n in sys.argv[1:] if n.replace('_','-').replace('.','-') not in h))"

# Reports how the skills' scripts will run. Installs nothing.
show_runtime() {
  local packages="$1" cand out version missing
  echo
  echo "Running the skills' scripts:"
  if command -v uv >/dev/null 2>&1; then
    echo "  uv $(uv --version 2>/dev/null | awk '{ print $2 }') found: the scripts run with 'uv run', which provides what they need."
    return 0
  fi
  for cand in python3 python "py -3"; do
    command -v "${cand%% *}" >/dev/null 2>&1 || continue
    # $cand and $packages are split into words on purpose.
    out="$($cand -c "$probe" $packages 2>/dev/null)" || continue   # e.g. the Microsoft Store stub
    version="$(printf '%s\n' "$out" | sed -n 1p)"
    missing="$(printf '%s\n' "$out" | sed -n 2p)"
    case "$version" in
      3.[0-8]|[012].*) echo "  uv not found, and $cand is Python $version; the scripts need 3.9 or newer."; continue ;;
      3.*) ;;
      *) continue ;;
    esac
    echo "  uv not found. The scripts will run with Python $version ($(native "$(command -v "${cand%% *}")"))."
    if [ -n "$missing" ]; then
      echo "  It lacks: $missing. Install uv (https://docs.astral.sh/uv/getting-started/installation/),"
      echo "  or run: $cand -m pip install $missing"
    else
      echo "  It has everything they need. (uv is still recommended: https://docs.astral.sh/uv/)"
    fi
    return 0
  done
  echo "  Neither uv nor Python 3.9+ was found. Install uv, which can also install Python:"
  echo "  https://docs.astral.sh/uv/getting-started/installation/"
}

ready=()
planned=()
for dir in "$repo"/skills/*/; do
  name="$(basename "$dir")"
  if [ -f "$dir/SKILL.md" ]; then ready+=("$name"); else planned+=("$name"); fi
done

if [ ${#only[@]} -gt 0 ]; then
  for name in "${only[@]}"; do
    [ -f "$repo/skills/$name/SKILL.md" ] || { echo "Not an installable skill in $repo/skills: $name" >&2; exit 1; }
  done
  ready=("${only[@]}")
fi

skills_dir="$(absolute "$skills_dir")"
if [ -z "$private_dir" ]; then
  # the folder recorded at the last install: the skills being installed first, then any other
  # TeachSkills skill already installed, so that a new skill shares their private folder
  candidates=()
  for name in ${ready[@]+"${ready[@]}"}; do candidates+=("$skills_dir/$name"); done
  for dir in "$skills_dir"/*/; do [ -d "$dir" ] && candidates+=("${dir%/}"); done
  for dir in ${candidates[@]+"${candidates[@]}"}; do
    if is_ours "$dir"; then
      private_dir="$(posix "$(json_get "$dir/local-config.json" private_dir)")"
      [ -n "$private_dir" ] && break
    fi
  done
fi
private_dir="$(absolute "${private_dir:-$HOME/.claude/teachskills}")"
commit="$(repo_commit)"

echo "TeachSkills: installing from $(native "$repo")"
echo "  skills folder:  $(native "$skills_dir")"
echo "  private folder: $(native "$private_dir")"
echo

installed=0
installed_dirs=()
for name in ${ready[@]+"${ready[@]}"}; do
  src="$repo/skills/$name"
  target="$skills_dir/$name"
  if [ -e "$target" ]; then
    if ! is_ours "$target" && [ "$force" -ne 1 ]; then
      echo "warning: $(native "$target") exists but was not installed from TeachSkills. Skipped; use --force to replace it." >&2
      continue
    fi
    rm -rf "${target:?}"
  fi

  # 1. A fresh copy, without the developer files and Python caches, plus its shared code.
  mkdir -p "$target"
  cp -R "$src/." "$target/"
  rm -rf "${target:?}/evals" "${target:?}/DESIGN.md"
  find "$target" -type d -name __pycache__ -prune -exec rm -rf {} +
  if [ -f "$src/shared.txt" ]; then
    while IFS= read -r item || [ -n "$item" ]; do
      item="$(printf '%s' "$item" | tr -d '\r' | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')"
      case "$item" in ''|'#'*) continue ;; esac
      [ -e "$repo/shared/$item" ] || { echo "$name/shared.txt lists '$item', which is not in shared/." >&2; exit 1; }
      mkdir -p "$(dirname "$target/shared/$item")"
      cp -R "$repo/shared/$item" "$target/shared/$item"
    done < "$src/shared.txt"
  fi

  # 2. The private files, from the templates, only if they are missing.
  preferences=""
  feedback_log=""
  notes=""
  for t in "$src"/feedback/*.template.md; do
    [ -f "$t" ] || continue
    file="$(basename "$t" .template.md).md"
    dest="$private_dir/$name/$file"
    if [ -e "$dest" ]; then
      notes="$notes  kept    $(native "$dest")"$'\n'
    else
      mkdir -p "$private_dir/$name"
      cp "$t" "$dest"
      notes="$notes  created $(native "$dest") (from the template)"$'\n'
    fi
    case "$file" in
      preferences.md) preferences="$(native "$dest")" ;;
      feedback-log.md) feedback_log="$(native "$dest")" ;;
    esac
  done

  # 3. local-config.json: where the installed skill finds the private files and the repo.
  version="$(skill_version "$src")"
  {
    printf '{\n'
    printf '  "installed_by": %s,\n' "$(json_string "$marker")"
    printf '  "skill": %s,\n' "$(json_string "$name")"
    printf '  "version": %s,\n' "$(json_string "$version")"
    printf '  "repo": %s,\n' "$(json_string "$(native "$repo")")"
    printf '  "commit": %s,\n' "$(json_string "$commit")"
    printf '  "installed_at": %s,\n' "$(json_string "$(date +%Y-%m-%dT%H:%M:%S)")"
    printf '  "private_dir": %s,\n' "$(json_string "$(native "$private_dir")")"
    printf '  "preferences": %s,\n' "$(json_string "$preferences")"
    printf '  "feedback_log": %s\n' "$(json_string "$feedback_log")"
    printf '}\n'
  } > "$target/local-config.json"

  if [ -n "$commit" ]; then from="commit $commit"; else from="no commit yet"; fi
  echo "$name $version ($from) -> $(native "$target")"
  printf '%s' "$notes"
  installed=$((installed + 1))
  installed_dirs+=("$src")
done

if [ ${#planned[@]} -gt 0 ]; then
  echo
  echo "Planned, not installable yet (no SKILL.md): $(IFS=,; echo "${planned[*]}" | sed 's/,/, /g')"
fi
if [ "$installed" -gt 0 ]; then
  show_runtime "$(script_packages "${installed_dirs[@]}")"
fi
echo
echo "Installed $installed skill(s). Start a new Claude Code session to use them."
