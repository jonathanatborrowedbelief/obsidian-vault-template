#!/usr/bin/env bash
# Obsidian vault bootstrap — downloads + installs all 11 community plugins,
# wires GitHub backup, verifies setup. Idempotent.
#
# Usage:
#   bash bootstrap.sh                              # plugins only
#   bash bootstrap.sh --create-repo NAME           # plugins + create private GitHub repo
#   bash bootstrap.sh --skip-plugins               # repo only
#
# Run from inside the cloned vault directory:
#   cd ~/Obsidian && bash bootstrap.sh

set -euo pipefail

VAULT_DIR="$(pwd)"
PLUGINS_DIR="${VAULT_DIR}/.obsidian/plugins"
CREATE_REPO=""
SKIP_PLUGINS=0

# ---- args ----
while [[ $# -gt 0 ]]; do
  case "$1" in
    --create-repo) CREATE_REPO="$2"; shift 2 ;;
    --skip-plugins) SKIP_PLUGINS=1; shift ;;
    -h|--help)
      grep '^#' "$0" | sed 's/^#//'; exit 0 ;;
    *) echo "Unknown: $1"; exit 1 ;;
  esac
done

# ---- sanity ----
if [[ ! -d ".obsidian" ]]; then
  echo "❌ No .obsidian/ here. Run from inside the cloned vault dir."
  exit 1
fi

for cmd in curl unzip jq; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "❌ Missing: $cmd"
    [[ "$cmd" == "jq" ]] && echo "   Install: brew install jq"
    exit 1
  fi
done

# ---- plugin list: id|github-repo ----
PLUGINS=(
  "templater-obsidian|SilentVoid13/Templater"
  "periodic-notes|liamcain/obsidian-periodic-notes"
  "obsidian-local-images-plus|Sergei-Korneev/obsidian-local-images-plus"
  "obsidian-git|Vinzent03/obsidian-git"
  "dataview|blacksmithgu/obsidian-dataview"
  "calendar|liamcain/obsidian-calendar-plugin"
  "obsidian-tasks-plugin|obsidian-tasks-group/obsidian-tasks"
  "quickadd|chhoumann/quickadd"
  "nldates-obsidian|argenos/nldates-obsidian"
  "omnisearch|scambier/obsidian-omnisearch"
  "smart-connections|brianpetro/obsidian-smart-connections"
)

install_plugin() {
  local id="$1" repo="$2"
  local dest="${PLUGINS_DIR}/${id}"

  if [[ -f "${dest}/main.js" ]]; then
    echo "  ✓ ${id} (already installed)"
    return 0
  fi

  mkdir -p "$dest"
  local api="https://api.github.com/repos/${repo}/releases/latest"
  local json
  json=$(curl -sL "$api")
  local tag
  tag=$(echo "$json" | jq -r '.tag_name // empty')
  if [[ -z "$tag" ]]; then
    echo "  ✗ ${id}: no release found ($repo)"
    return 1
  fi

  # Try files individually first (newer plugins ship raw assets)
  local got=0
  for f in main.js manifest.json styles.css; do
    local url
    url=$(echo "$json" | jq -r --arg f "$f" '.assets[] | select(.name==$f) | .browser_download_url' | head -1)
    if [[ -n "$url" && "$url" != "null" ]]; then
      curl -sL "$url" -o "${dest}/${f}" && got=1
    fi
  done

  # Fallback: zip asset
  if [[ "$got" -eq 0 ]]; then
    local zip_url
    zip_url=$(echo "$json" | jq -r '.assets[] | select(.name|test("\\.zip$")) | .browser_download_url' | head -1)
    if [[ -n "$zip_url" && "$zip_url" != "null" ]]; then
      local tmp
      tmp=$(mktemp -d)
      curl -sL "$zip_url" -o "${tmp}/p.zip"
      unzip -qo "${tmp}/p.zip" -d "$tmp"
      # find main.js inside extracted tree
      local mjs
      mjs=$(find "$tmp" -name main.js -type f | head -1)
      if [[ -n "$mjs" ]]; then
        local src_dir
        src_dir=$(dirname "$mjs")
        cp "${src_dir}/"main.js "${src_dir}/"manifest.json "$dest/" 2>/dev/null
        [[ -f "${src_dir}/styles.css" ]] && cp "${src_dir}/styles.css" "$dest/"
        got=1
      fi
      rm -rf "$tmp"
    fi
  fi

  if [[ "$got" -eq 1 ]] && [[ -f "${dest}/main.js" ]]; then
    echo "  ✓ ${id} ($tag)"
  else
    echo "  ✗ ${id}: download failed"
    return 1
  fi
}

# ---- install plugins ----
if [[ "$SKIP_PLUGINS" -eq 0 ]]; then
  echo "→ Installing 11 community plugins..."
  mkdir -p "$PLUGINS_DIR"
  failures=0
  for entry in "${PLUGINS[@]}"; do
    id="${entry%%|*}"
    repo="${entry##*|}"
    install_plugin "$id" "$repo" || failures=$((failures+1))
  done
  if [[ "$failures" -gt 0 ]]; then
    echo "⚠ ${failures} plugin(s) failed — install those manually via Obsidian Settings → Community plugins → Browse"
  fi
fi

# ---- enable community plugins (write enabled list) ----
# .obsidian/community-plugins.json already in template, but make sure it exists
if [[ ! -f ".obsidian/community-plugins.json" ]]; then
  echo "→ Writing community-plugins.json"
  cat > .obsidian/community-plugins.json <<'EOF'
[
  "templater-obsidian",
  "periodic-notes",
  "obsidian-local-images-plus",
  "dataview",
  "calendar",
  "obsidian-tasks-plugin",
  "quickadd",
  "nldates-obsidian",
  "omnisearch",
  "smart-connections",
  "obsidian-git"
]
EOF
fi

# ---- GitHub repo (optional) ----
if [[ -n "$CREATE_REPO" ]]; then
  echo "→ Creating private GitHub repo: $CREATE_REPO"
  if ! command -v gh >/dev/null 2>&1; then
    echo "  ✗ gh CLI not installed. Install: brew install gh && gh auth login"
  else
    if ! gh auth status >/dev/null 2>&1; then
      echo "  ✗ gh not authenticated. Run: gh auth login"
    else
      git remote remove origin 2>/dev/null || true
      gh repo create "$CREATE_REPO" --private --source=. --remote=origin --push
      echo "  ✓ Repo created + pushed"
    fi
  fi
fi

# ---- summary ----
echo ""
echo "━━━ Setup complete ━━━"
echo ""
echo "Next:"
echo "  1. Open Obsidian → Open folder as vault → ${VAULT_DIR}"
echo "  2. Trust author → Yes"
echo "  3. Enable community plugins prompt → Turn on"
echo "  4. (Optional) Install Obsidian Web Clipper browser extension; set vault to '$(basename "$VAULT_DIR")', note location to 'raw'"
echo ""
echo "Verify:"
echo "  Cmd+P → 'Periodic Notes: Open daily note' should create daily/$(date +%Y-%m-%d).md"
echo "  Drag any image into a note — should land in assets/"
