#!/bin/sh
# Сборка и публикация docs/ в ветку gh-pages (GitHub Pages)
set -e
cd "$(dirname "$0")"
python3 -B build.py
git fetch -q --depth=1 origin gh-pages
tmp=$(mktemp -d)
export GIT_INDEX_FILE="$tmp/index"
git --work-tree=docs add -A -f .
tree=$(git write-tree)
commit=$(git commit-tree "$tree" -p FETCH_HEAD -m "Публикация $(date +%F_%T)")
unset GIT_INDEX_FILE
git push -q origin "$commit:refs/heads/gh-pages"
echo "Опубликовано $commit"
