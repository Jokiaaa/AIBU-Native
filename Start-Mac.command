#!/bin/bash
cd "$(dirname "$0")" || exit 1
result=1
for interpreter in python3 /opt/homebrew/bin/python3 /usr/local/bin/python3 /Library/Frameworks/Python.framework/Versions/Current/bin/python3 "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3"; do
  if "$interpreter" -I -B -c 'import sys; sys.exit(sys.version_info < (3,10))' 2>/dev/null; then
    "$interpreter" -I -X utf8 -B start.py
    result=$?
    break
  fi
done
if [ "$result" != 0 ]; then echo '请确认 Python 3.10 或更新版本可用，并检查以上信息。'; fi
if [ -t 0 ]; then read -r -p '按回车关闭窗口。'; fi
exit "$result"
