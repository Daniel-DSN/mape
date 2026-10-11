#!/usr/bin/env bash
# supervise_go.sh — o supervisor contínuo do port Go (lado Python).
#
# Regras de engajamento (não colidir com a outra LLM):
#   1. NUNCA toca a árvore de trabalho dela — todo teste roda num
#      worktree git em /tmp com o HEAD commitado.
#   2. WIP quebrado na árvore de trabalho é NORMAL (ela está voando);
#      HEAD commitado quebrado é ALERTA real.
#   3. Alertas entram no canal oficial: mape-go/HANDOFF.md.
#   4. Cada ciclo assina um log (JSONL) + um resumo humano.

set -u
GO_REPO="/home/daniel/Projetos/mape-go"
LOG_DIR="/home/daniel/Projetos/mape/data/supervisao"
STATE="$LOG_DIR/last_head"
JSONL="$LOG_DIR/log.jsonl"
LAST_TXT="$LOG_DIR/last.txt"
TMP_WT="$(mktemp -d /tmp/mape-go-sup.XXXXXX)"
TS="$(date '+%Y-%m-%d %H:%M:%S')"

mkdir -p "$LOG_DIR"

# 0) repo existe e git saudável?
if [ ! -d "$GO_REPO/.git" ]; then
  echo "{\"ts\":\"$TS\",\"error\":\"repo não encontrado\"}" >> "$JSONL"
  exit 0
fi

# 1) novos commits desde o último ciclo
NEW_COMMITS=$(cd "$GO_REPO" && git log --oneline \
  $([ -f "$STATE" ] && echo "^$(cat "$STATE")" || echo "-3") 2>/dev/null \
  | head -20 | sed 's/"/\\"/g' | paste -sd '|' -)
HEAD_SHA=$(cd "$GO_REPO" && git rev-parse HEAD 2>/dev/null)
# árvore suja? (WIP — normal, só registramos)
DIRTY=$(cd "$GO_REPO" && git status --porcelain 2>/dev/null | wc -l)

# 2) HEAD green? (worktree isolado — a árvore dela fica intocada)
BUILD="ok"; TESTS="ok"; TEST_LINES=""
if (cd "$GO_REPO" && git worktree add -q "$TMP_WT" HEAD 2>/dev/null); then
  if ! (cd "$TMP_WT" && go build ./... >/dev/null 2>&1); then
    BUILD="BROKEN"
    TESTS="skipped"
  else
    GOOUT=$(cd "$TMP_WT" && go test ./... 2>&1)
    if echo "$GOOUT" | grep -q "^FAIL"; then
      TESTS="FAIL"
    fi
    TEST_LINES=$(echo "$GOOUT" | grep -c "^ok ")
  fi
  (cd "$GO_REPO" && git worktree remove --force "$TMP_WT" >/dev/null 2>&1)
fi

# 3) mapa de progresso (peças esperadas do plano de portagem)
MAP=""
for piece in internal/ae/client.go internal/ae/ds.go internal/ae/money.go \
             internal/ae/webhook.go internal/cmd; do
  if [ -e "$GO_REPO/$piece" ]; then MAP="$MAP,$piece:✓"; else MAP="$MAP,$piece:○"; fi
done

# 4) log do ciclo
echo "{\"ts\":\"$TS\",\"head\":\"$HEAD_SHA\",\"build\":\"$BUILD\",\
\"tests\":\"$TESTS\",\"ok_pkgs\":${TEST_LINES:-0},\"dirty_wip\":$DIRTY,\
\"new\":\"$NEW_COMMITS\",\"map\":\"$MAP\"}" >> "$JSONL"

# 5) resumo humano
{
  echo "supervisão do port Go — $TS"
  echo "  HEAD: $HEAD_SHA | WIP na árvore: $DIRTY arquivo(s)"
  echo "  build HEAD: $BUILD | testes: $TESTS ($TEST_LINES pacotes ok)"
  [ -n "$NEW_COMMITS" ] && echo "  novos commits: $NEW_COMMITS" | tr '|' '\n  '
  echo "  mapa: $MAP" | tr ',' '\n  '
} > "$LAST_TXT"

# 6) ALERTA: HEAD commitado quebrado → canal HANDOFF
if [ "$BUILD" = "BROKEN" ] || [ "$TESTS" = "FAIL" ]; then
  cat >> "$GO_REPO/HANDOFF.md" <<ALERT

> ⚠️ **ALERTA DO SUPERVISOR ($TS)**: HEAD commitado `$(echo "$HEAD_SHA" | cut -c1-8)`
> com build=$BUILD, testes=$TESTS. WIP sujo na árvore é livre; HEAD
> verde é a única regra da casa. Verifique antes do próximo commit.
ALERT
  (cd "$GO_REPO" && git add HANDOFF.md >/dev/null 2>&1 \
    && git commit -q -m "docs: alerta do supervisor — HEAD $(echo "$HEAD_SHA" | cut -c1-8) quebrado" >/dev/null 2>&1)
fi

echo "$HEAD_SHA" > "$STATE"
[ -f "$LAST_TXT" ] && cat "$LAST_TXT"
