# Your own library

Shares learned steps between your computers. One code is one group; nobody else sees what is in it.

1. Make a long random code, for example with `openssl rand -hex 24`, and keep it in your password manager.
2. `npx wrangler deploy`
3. Give the server the SHA-256 of the code, never the code itself: `printf %s "$CODE" | shasum -a 256 | cut -d' ' -f1 | npx wrangler secret put GROUPS` (several groups: separate with commas)
4. On each computer: `pc library https://YOUR-WORKER-ADDRESS`, then paste the code.
