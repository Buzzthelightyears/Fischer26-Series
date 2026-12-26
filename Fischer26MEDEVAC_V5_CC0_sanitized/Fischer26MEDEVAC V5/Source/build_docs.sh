#!/bin/bash
# Fischer26MEDEVAC V5 casevac UGV
# Rights owner: Fischer Ventures EOOD (Bulgaria). Inventor: Jan Fischer. Proprietary, all rights reserved.
#
# Compiles every document to its own PDF and one combined PDF.
# Every page carries the rights owner and inventor in the running header and footer;
# the PDF metadata names them as well.
set -e
cd "$(dirname "$0")"
rm -rf docs/pdf; mkdir -p docs/pdf
TEX=$(mktemp --suffix=.tex)
cat > "$TEX" <<'EOF'
\usepackage{fancyhdr}
\usepackage{lastpage}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\footnotesize Fischer26MEDEVAC V5 casevac UGV}
\fancyhead[R]{\footnotesize Proprietary, all rights reserved}
\fancyfoot[L]{\footnotesize Rights owner: Fischer Ventures EOOD (Bulgaria) \quad Inventor: Jan Fischer}
\fancyfoot[R]{\footnotesize \thepage\ / \pageref{LastPage}}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0.4pt}
\fancypagestyle{plain}{\fancyhf{}%
  \fancyhead[L]{\footnotesize Fischer26MEDEVAC V5 casevac UGV}%
  \fancyhead[R]{\footnotesize Proprietary, all rights reserved}%
  \fancyfoot[L]{\footnotesize Rights owner: Fischer Ventures EOOD (Bulgaria) \quad Inventor: Jan Fischer}%
  \fancyfoot[R]{\footnotesize \thepage\ / \pageref{LastPage}}}
EOF
COMMON=(--pdf-engine=xelatex -V geometry:margin=2cm -V geometry:headheight=14pt -V mainfont="DejaVu Sans" -V fontsize=10pt
        -H "$TEX"
        -M author="Jan Fischer (inventor); Fischer Ventures EOOD, Bulgaria (rights owner)"
        -M subject="Fischer26MEDEVAC V5 casevac UGV. Proprietary to Fischer Ventures EOOD. Inventor Jan Fischer."
        -M keywords="Fischer26MEDEVAC V5, Fischer Ventures EOOD, Jan Fischer, proprietary")
# Document order: README, then docs 01..16 in numeric order (14 EN before 14 UK).
DOCS=$(ls 00_README.md docs/[0-9][0-9]_*.md 2>/dev/null | LC_ALL=C sort -V)
for f in $DOCS; do
  b=$(basename "$f" .md)
  t=$(grep -m1 '^# ' "$f" | sed 's/^# //')
  pandoc "$f" -o "docs/pdf/$b.pdf" "${COMMON[@]}" -M pagetitle="$t"
done
pandoc $DOCS -o docs/pdf/Fischer26MEDEVAC_V5_complete.pdf "${COMMON[@]}" --toc \
  -V title="Fischer26MEDEVAC V5 casevac UGV, engineering package" \
  -V author="Inventor: Jan Fischer. Rights owner: Fischer Ventures EOOD, Bulgaria."
rm -f "$TEX"
echo "PDFs in docs/pdf"
