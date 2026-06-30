# Case File Reader AI — Admin Setup (one time, ~10 minutes)

This connects your secret Gemini key so clients can use the tool with **no key and
no password** — they just open the link and upload. You do this once. Clients never
see any of this.

Two parts:
1. Create a free **Cloudflare Worker** that holds your key secretly.
2. Tell the webpage where that Worker lives.

---

## Part 1 — Create the Worker (holds your key)

1. Go to https://dash.cloudflare.com and **Sign up** for a free account (or log in).
2. Left menu: **Workers & Pages**  →  **Create**  →  **Start with Hello World!**  →  **Deploy**.
3. After it deploys, click **Edit code**.
4. **Delete everything** in the editor, then open the file `worker.js` from this
   project, copy ALL of it, paste it in, and click **Deploy** (top right).
5. Copy the Worker's address — it looks like:
   `https://casefile-reader.YOURNAME.workers.dev`
   (Save it — you need it in Part 2.)

### Add your one secret
6. Go to the Worker's page → **Settings** → **Variables and Secrets**.
7. Add this, as type **Secret** (click **Encrypt**), then **Save / Deploy**:
   - **Name:** `GEMINI_API_KEY`  **Value:** your real Gemini key
     (get one at https://aistudio.google.com/apikey)

That's the only secret. There is no password.

---

## Part 2 — Connect the webpage to the Worker

In `index.html`, near the top of the script, find:

```js
const WORKER_URL = "PASTE_YOUR_WORKER_URL_HERE";
```

Replace the placeholder with your Worker address:

```js
const WORKER_URL = "https://casefile-reader.YOURNAME.workers.dev";
```

Save and push. The live page updates in about a minute.

---

## Done — what to send your clients

- **Just the link:** https://aalisinaa.github.io/legal-pdf-processor/

They open it, upload a PDF, click **Process document**, and download the analysis.
Nothing else.

---

## IMPORTANT — protect your spending (read this)

Because there is no password, anyone who gets the link can use your key. To make sure
that can never cost you money:

- **Keep your Gemini key on the FREE tier (do not enable billing on it).** On the free
  tier the key simply stops working when the daily free limit is reached — it can never
  run up a charge. This is the safest setting for an open client test.
- If you later enable billing for bigger documents, set a **budget cap / alert** in
  Google Cloud Billing so you're never surprised.
- Share the link only with the clients you want testing it. It's unlisted, so no one
  finds it by accident.

> Trade-off to know: on the free tier, very large PDFs (hundreds of pages) may hit the
> daily limit and some chunks will fail. Normal-size documents are fine. If clients need
> huge files with no limits, that's when you'd enable billing (with a budget cap).

## Notes
- Your key is stored only inside Cloudflare as an encrypted Secret. It is never in the
  webpage and never on GitHub.
- Free Cloudflare Workers allow 100,000 requests/day — far more than enough.
- To change the webpage address Cloudflare trusts, edit the `ALLOWED_ORIGIN` line at the
  top of `worker.js` and Deploy again.
