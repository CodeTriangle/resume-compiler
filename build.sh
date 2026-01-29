#!/bin/sh

usage() {
	echo "usage: $0 [cfgname]"
	exit
}

[ -z "$1" ] && usage

set -ex

cfgname="$1"
outdir="out/$cfgname"
texfile="$outdir/$cfgname.tex"
pdffile="$outdir/$cfgname.pdf"

mkdir -p "$outdir"
python generate.py "configs/$cfgname.json" >"$texfile"
pdflatex -output-directory="$outdir" "$texfile"
cp "$pdffile" .
