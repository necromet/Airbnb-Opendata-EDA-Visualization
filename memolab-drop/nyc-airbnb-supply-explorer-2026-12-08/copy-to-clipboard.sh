#!/bin/zsh
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
HTML_FILE="$DIR/00-COPY-TO-MEMOLAB.html"

if [ ! -f "$HTML_FILE" ]; then
  echo "Missing $HTML_FILE" >&2
  exit 1
fi

osascript -l JavaScript - "$HTML_FILE" <<'JXA'
ObjC.import('Foundation');
ObjC.import('AppKit');

function run(argv) {
  const path = argv[0];
  const raw = $.NSString.stringWithContentsOfFileEncodingError(path, $.NSUTF8StringEncoding, null);
  if (!raw) throw new Error('Could not read ' + path);
  const htmlDoc = ObjC.unwrap(raw);
  const markerStart = '<script type="application/json" id="memolab-payload">';
  const startIdx = htmlDoc.indexOf(markerStart);
  if (startIdx === -1) throw new Error('Payload script tag not found');
  const jsonStart = startIdx + markerStart.length;
  const endIdx = htmlDoc.indexOf('<\/script>', jsonStart);
  if (endIdx === -1) throw new Error('Payload closing script tag not found');
  const payload = JSON.parse(htmlDoc.slice(jsonStart, endIdx).replace(/<\\\/script/g, '</script'));

  const pb = $.NSPasteboard.generalPasteboard;
  pb.clearContents;
  pb.setStringForType($(payload.fullHtml), $.NSPasteboardTypeHTML);
  pb.setStringForType($(payload.fullMarkdown), $.NSPasteboardTypeString);
  return 'Copied MemoLab HTML + Markdown fallback to macOS clipboard.';
}
JXA
