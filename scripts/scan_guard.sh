#!/bin/bash
# Lets only one scheduled job scan run at a time. When Claude opens after missed runs, every missed scan
# fires at once; the first to claim the lock runs and the rest print SKIP and stop.
# Prints RUN (go ahead) or SKIP (a scan started less than WINDOW_HOURS ago).
cd "$(dirname "$0")/.." || exit 1
WINDOW_HOURS=${WINDOW_HOURS:-3}
LOCK=data/.scan_lock
now=$(date +%s)
# A LinkedIn search still running (any age) always blocks a new scan: overlapping searches double the traffic.
if [ -f data/.search.pid ]; then
  pid=$(cat data/.search.pid 2>/dev/null)
  if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
    echo "SKIP (a LinkedIn search from an earlier scan is still running, pid $pid)"; exit 0
  fi
fi
if [ -d "$LOCK" ]; then
  started=$(cat "$LOCK/started" 2>/dev/null || echo 0)
  if [ $((now - started)) -lt $((WINDOW_HOURS * 3600)) ]; then
    echo "SKIP (a scan started $(( (now - started) / 60 )) min ago)"; exit 0
  fi
  mv "$LOCK" "$LOCK.old.$$" 2>/dev/null && rm -rf "$LOCK.old.$$"
fi
if mkdir "$LOCK" 2>/dev/null; then
  echo "$now" > "$LOCK/started"; echo RUN
else
  echo "SKIP (another scan just started)"
fi
