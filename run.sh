#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ -x "$(command -v java)" ]; then :; else echo "未找到 java，请先安装 JDK 17 或更高版本并加入 PATH。" >&2; exit 1; fi
if [ ! -f dist/PageLab.jar ]; then bash build.sh; fi
exec java -jar dist/PageLab.jar
