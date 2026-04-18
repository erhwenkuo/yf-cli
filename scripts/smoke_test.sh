#!/usr/bin/env bash
# End-to-end smoke test — runs every command against real Yahoo Finance API.
# Usage: bash scripts/smoke_test.sh
# Requires: source .venv/bin/activate before running.

set -euo pipefail

PASS=0
FAIL=0
TICKER="AAPL"

run() {
    local desc="$1"; shift
    printf "  %-55s" "$desc"
    if "$@" > /dev/null 2>&1; then
        echo "✓"
        ((PASS++)) || true
    else
        echo "✗  FAILED: $*"
        ((FAIL++)) || true
    fi
}

echo ""
echo "yf CLI smoke test  (ticker: $TICKER)"
echo "======================================"

echo ""
echo "── Meta ──────────────────────────────────────────────"
run "yf --version"            yf --version
run "yf --help"               yf --help
run "yf completion"           yf completion

echo ""
echo "── Quote & History ───────────────────────────────────"
run "yf quote $TICKER"                          yf quote "$TICKER"
run "yf quote $TICKER MSFT GOOGL"               yf quote "$TICKER" MSFT GOOGL
run "yf quote $TICKER --output json"            yf quote "$TICKER" --output json
run "yf history $TICKER"                        yf history "$TICKER"
run "yf history $TICKER --period 5d"            yf history "$TICKER" --period 5d
run "yf history $TICKER --interval 1wk"         yf history "$TICKER" --interval 1wk
run "yf history $TICKER --output csv"           yf history "$TICKER" --output csv

echo ""
echo "── Company Info ──────────────────────────────────────"
run "yf info $TICKER"                           yf info "$TICKER"
run "yf info $TICKER --output json"             yf info "$TICKER" --output json
run "yf dividends $TICKER"                      yf dividends "$TICKER"
run "yf splits $TICKER"                         yf splits "$TICKER"
run "yf actions $TICKER"                        yf actions "$TICKER"

echo ""
echo "── Financials ────────────────────────────────────────"
run "yf financials $TICKER"                                       yf financials "$TICKER"
run "yf financials $TICKER --type balance"                        yf financials "$TICKER" --type balance
run "yf financials $TICKER --type cashflow --freq quarterly"      yf financials "$TICKER" --type cashflow --freq quarterly
run "yf financials $TICKER --output csv"                          yf financials "$TICKER" --output csv

echo ""
echo "── Analyst & Ownership ───────────────────────────────"
run "yf analyst $TICKER"                                yf analyst "$TICKER"
run "yf analyst $TICKER --type recommendations"         yf analyst "$TICKER" --type recommendations
run "yf analyst $TICKER --type upgrades"                yf analyst "$TICKER" --type upgrades
run "yf analyst $TICKER --type estimates"               yf analyst "$TICKER" --type estimates
run "yf holders $TICKER"                                yf holders "$TICKER"
run "yf holders $TICKER --type institutional"           yf holders "$TICKER" --type institutional
run "yf calendar $TICKER"                               yf calendar "$TICKER"

echo ""
echo "── Options ───────────────────────────────────────────"
run "yf options $TICKER"                                yf options "$TICKER"

echo ""
echo "── Search & Screen ───────────────────────────────────"
run "yf search apple --type quotes"             yf search apple --type quotes
run "yf search apple --type news --limit 3"     yf search apple --type news --limit 3
run "yf screen --list"                          yf screen --list
run "yf screen --preset most-active --limit 5"  yf screen --preset most-active --limit 5

echo ""
echo "── Market ────────────────────────────────────────────"
run "yf market"                                 yf market
run "yf market --list"                          yf market --list
run "yf market --sector technology"             yf market --sector technology

echo ""
echo "── News ──────────────────────────────────────────────"
run "yf news $TICKER --limit 3"                 yf news "$TICKER" --limit 3
run "yf news $TICKER --verbose --limit 2"       yf news "$TICKER" --verbose --limit 2

echo ""
echo "======================================"
echo "Results: ${PASS} passed, ${FAIL} failed"
echo ""
[[ $FAIL -eq 0 ]]
