---
name: AutoSEO Playbook
description: Standard operating procedure for identifying SEO drop-offs and submitting automated PR fixes.
tools:
  - fetch_gsc_data
  - fetch_pagespeed_data
  - generate_auto_pr
---

# Dasha- AutoSEO Playbook

When the user asks to perform an SEO audit or optimize a page, follow this exact workflow:

1. **Data Discovery:** Use `fetch_gsc_data` to identify pages with dropping impressions or low CTR.
2. **Technical Audit:** Run `fetch_pagespeed_data` on the identified URLs to find technical bottlenecks.
3. **Content & PR Generation:** Once the weak points are identified, use the `generate_auto_pr` tool to rewrite the content for better discoverability and automatically commit it to the repository as a Pull Request.
4. **Report:** Present the created PR link and the summary of optimizations to the user.