#!/bin/bash
# The one turn for heavy work on this Mac, shared by every film. Sourced (never run on its own) at the start of
# stills.sh and of every render.sh step, before the type check and the bundle; the turn is held until that script
# ends, for any reason, and is let go then.
#
# The turn is a directory at one fixed path ($TURN: in your home folder, or FILM_TURN if it is set). Making a directory either happens or does not, so two scripts can
# never both take it. The holder writes its process id and that process's start time into it; a waiter that finds the
# holder gone (or the id now used by another process) clears the turn and takes it.
#
# Exit codes: 2 film.json missing or wrong; 3 a render or still that did not take the turn
# was still running after the wait; 4 under 8 GiB free on the data volume; 5 the turn was
# still held by a live script after the wait. A script that cannot get the turn says what it waits on, waits up to
# TURN_WAIT seconds (480), then gives up with 3 or 5: look at what holds it before trying again.
#
# Before the work starts it writes disk, swap, and memory into the film's log (film.json "log"), newest on top.
TURN=${FILM_TURN:-$HOME/.film-tools.turn.lock}
TURN_WAIT=${TURN_WAIT:-480}

_log=$(python3 -I tools/film.py log) || exit 2
_deadline=$(($(date +%s) + TURN_WAIT))
_owner() { cat "$TURN/owner" 2>/dev/null || true; } # the callers run under set -e
_alive() { # $1: an owner record; true while its process runs (the same id with the same start time)
  local pid start
  pid=$(sed -n 1p <<<"$1")
  start=$(sed -n 2p <<<"$1")
  [ -n "$pid" ] && [ "$(ps -o lstart= -p "$pid" 2>/dev/null)" = "$start" ]
}
_who() { sed -n 4p <<<"$1" | tr -d '\n'; printf ' (pid %s, since %s)' "$(sed -n 1p <<<"$1")" "$(sed -n 3p <<<"$1")"; }
_release() { [ "$(sed -n 1p "$TURN/owner" 2>/dev/null)" = "$$" ] && rm -rf "$TURN"; }

_said=
while ! mkdir "$TURN" 2>/dev/null; do
  o=$(_owner)
  # a turn whose holder is gone, or that has had no owner for 20 s (its taker died between the two steps), is
  # cleared by one waiter at a time, and only if it still holds the same record
  if { [ -n "$o" ] && ! _alive "$o"; } || { [ -z "$o" ] && [ $(($(date +%s) - $(stat -f %m "$TURN" 2>/dev/null || date +%s))) -gt 20 ]; }; then
    if mkdir "$TURN.clear" 2>/dev/null; then
      if [ "$(_owner)" = "$o" ]; then
        rm -rf "$TURN"
        if [ -n "$o" ]; then echo "guard: cleared the turn left by $(_who "$o"), which is no longer running" >&2; else echo "guard: cleared a turn left with no owner for 20 s (its taker died while taking it)" >&2; fi
      fi
      rmdir "$TURN.clear" 2>/dev/null || true
      continue
    elif [ $(($(date +%s) - $(stat -f %m "$TURN.clear" 2>/dev/null || date +%s))) -gt 30 ]; then
      rmdir "$TURN.clear" 2>/dev/null || true
    fi
  fi
  if [ "$o" != "$_said" ] && [ -n "$o" ]; then
    echo "guard: waiting for the turn, held by $(_who "$o")" >&2
    _said=$o
  fi
  if [ "$(date +%s)" -ge "$_deadline" ]; then
    echo "guard: gave up after ${TURN_WAIT} s; the turn is still held by $(_who "$o"). Look at that before trying again." >&2
    exit 5
  fi
  sleep 2
done
printf '%s\n%s\n%s\n%s\n' "$$" "$(ps -o lstart= -p $$)" "$(date '+%Y-%m-%d %H:%M:%S %Z')" "$PWD: ${GUARD_WHAT:-a render}" >"$TURN/owner.tmp"
mv "$TURN/owner.tmp" "$TURN/owner"
trap _release EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

# A render or still that did not take the turn. The pattern is written with [r] so that it never matches its own text:
# a shell whose command line held the plain phrase would read as a running render to every builder on this Mac.
_said=
while pgrep -f "[r]emotion (render|still)" >/dev/null; do
  if [ -z "$_said" ]; then
    echo "guard: holding the turn, and waiting for a render or still that did not take it: $(pgrep -f "[r]emotion (render|still)" | head -3 | tr '\n' ' ')" >&2
    _said=1
  fi
  if [ "$(date +%s)" -ge "$_deadline" ]; then
    echo "guard: gave up after ${TURN_WAIT} s; a render or still that did not take the turn is still running. Look at it before trying again." >&2
    exit 3
  fi
  sleep 2
done

free_g=$(df -g /System/Volumes/Data | awk 'NR==2 {print $4}')
if [ "$free_g" -lt 8 ]; then
  echo "guard: only ${free_g} GiB free on the data volume, not starting (ask before deleting any files)" >&2
  exit 4
fi
swap=$(sysctl -n vm.swapusage | sed 's/  */ /g')
mem=$(memory_pressure | awk -F': ' '/free percentage/ {print $2}')
line="- $(date '+%Y-%m-%d %H:%M:%S %Z'): BUILD machine before ${GUARD_WHAT:-a render}: disk ${free_g} GiB free, swap ${swap}, memory ${mem} free"
if [ -f "$_log" ]; then { echo "$line"; cat "$_log"; } >"$_log.tmp"; else echo "$line" >"$_log.tmp"; fi
mv "$_log.tmp" "$_log"
