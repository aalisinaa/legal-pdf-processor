# Case File Reader AI — Admin Setup (one time, ~15 minutes)

This connects your secret Gemini key so lawyers can use the tool **without their
own key**. You do this once. Lawyers never see any of this.

There are two parts:
1. Create a free **Cloudflare Worker** that holds your key secretly.
2. Tell the webpage where that Worker lives.

---

## Part 1 — Create the Worker (holds your key)

1. Go to https://dash.cloudflare.com and **Sign up** for a free account (or log in).
2. In the left menu, click **Compute (Workers)**  →  **Workers & Pages**.
3. Click **Create**  →  **Start with Hello World!**  →  **Get started**.
4. Give it a name, e.g. `casefile-reader`. Click **Deploy**.
5. After it deploys, click **Edit code** (or **Continue to project** → **Edit code**).
6. **Delete everything** in the code editor, then open the file `worker.js` from this
   project, copy ALL of it, and paste it in. Click **Deploy** (top right).
7. Copy the Worker's address — it looks like:
   `https://casefile-reader.YOURNAME.workers.dev`
   (You'll see it on the Worker's page. Save it — you need it in Part 2.)

### Add your two secrets
8. Go back to the Worker's page → **Settings** → **Variables and Secrets**
   (older menus call this **Settings → Variables**).
9. Add these two, each as type **Secret** (click **Encrypt**), then **Save / Deploy**:
   - **Name:** `GEMINI_API_KEY`  **Value:** your real Gemini key
     (get one at https://aistudio.google.com/apikey)
   - **Name:** `APP_PASSWORD`  **Value:** a password you invent (e.g. `casefile2026`)
     — this is what you give your lawyers.

> If you ever want the webpage to live at a different address than
> `https://aalisinaa.github.io`, change the `ALLOWED_ORIGIN` line at the top of
> `worker.js` to match, then Deploy again.

---

## Part 2 — Connect the webpage to the Worker

Send me (or paste into `index.html`) the Worker address from step 7. In `index.html`
find this line near the top of the script:

```js
const WORKER_URL = "PASTE_YOUR_WORKER_URL_HERE";
```

Replace the placeholder with your Worker address, e.g.:

```js
const WORKER_URL = "https://casefile-reader.YOURNAME.workers.dev";
```

Save and push. The live page updates in about a minute.

---

## Done — what to send your lawyers

- **Link:** https://aalisinaa.github.io/legal-pdf-processor/
- **Password:** the `APP_PASSWORD` you chose

They open the link, enter the password, upload a PDF, click **Process document**,
and download the analysis. They never need a Gemini key.

---

## Notes
- Your key is stored only inside Cloudflare as an encrypted Secret. It is never in
  the webpage and never on GitHub.
- The password is a light gate to stop strangers from using your key. To change it,
  edit `APP_PASSWORD` in the Worker and tell your lawyers the new one.
- Free Cloudflare Workers allow 100,000 requests/day — far more than enough.
