---
reviewed: 2026-12-16
---
# Threat model

This covers the `linkblog_commons` library and CLI. They turn a link post into a Hugo file and an Atom feed. This repo is public.

## Assets
- The content folder of the site that calls `hugo_render`: the library writes files there.
- The published feed: readers trust its links and text.

## Entry points / trust boundaries
- E1 `LinkPost` fields (URL, timestamp, comment, tags). The caller supplies them, and they can come from a person or a script.
- E2 The CLI arguments and the JSON file or stdin for `feed`. A shell or a build step supplies them.
- E3 The output paths. The caller picks the directory and the feed file.

## Threats
- T1 (E1, tampering) A URL or tag with a control character or a line break breaks the front matter or the feed, or injects a field.
- T2 (E1, tampering) A URL with a scheme such as `javascript:` ends up as a link on the site.
- T3 (E3, tampering) A wrong output path makes the library write into the main post folder or over another file.
- T4 (E2, denial of service) A huge or malformed JSON input crashes a build with a stack trace.

## Mitigations
- T1 mitigated: `src/linkblog_commons/record.py` rejects control characters and U+2028 and U+2029 in the URL and the tags. `src/linkblog_commons/render.py` quotes each YAML value and refuses a raw newline.
- T2 mitigated: `src/linkblog_commons/record.py` accepts only `http` and `https` URLs with a host.
- T3 accepted risk: `render.py` writes to the directory the caller names. It needs the directory to exist and be writable, and it never creates one, so a typo fails loudly. The caller owns the path. The feed command overwrites its output file.
- T4 accepted risk: `src/linkblog_commons/cli.py` turns every error into one JSON line with a code, and it never prints a stack trace. It sets no limit on the input size.
