# Zissu Downloader — Render par FREE live karo (phone se)

Bhai, sab ready hai. Bas 2 account chahiye: **GitHub** (free) aur **Render** (free).
Render seedha zip upload nahi leta — woh GitHub se code uthata hai. Isliye pehle
files GitHub par dalni hongi, phir Render wahan se live karega. Card nahi lagega.

Pehle is zip ko phone me **unzip / extract** kar lo. Andar ye files hain:
`server.py`, `index.html`, `icon.png`, `requirements.txt`, `render.yaml`,
`Procfile`, `.python-version`, `README-RENDER.md`

---

## Step 1 — GitHub account banao (free)
1. Phone ke Chrome me **github.com** kholo.
2. **Sign up** dabao, email + password + username daalo, account bana lo.
   (Agar account pehle se hai toh **Sign in** kar lo.)

## Step 2 — GitHub par nayi repository banao
1. github.com par login ke baad **+** (plus) wala button dabao → **New repository**.
   (Ya seedha kholo: **github.com/new**)
2. **Repository name** me likho: `zissu-downloader`
3. **Public** select karo.
4. Neeche **Create repository** dabao.

## Step 3 — Files upload karo
1. Nayi repository ke page par **"uploading an existing file"** wala link dikhega,
   us par tap karo.
   (Agar na dikhe: **Add file** → **Upload files**)
2. **choose your files** dabao aur unzip ki hui **saari files** select karo
   (folder nahi, andar ki files — `server.py`, `index.html`, `icon.png`,
   `requirements.txt`, `render.yaml`, `Procfile`, `.python-version`,
   `README-RENDER.md`).
   - Note: `.python-version` kuch phones me hidden dikh sakti hai. Agar select
     na ho toh koi baat nahi, website phir bhi chalegi.
3. Neeche **Commit changes** dabao. Files GitHub par aa gayi.

## Step 4 — Render account banao (free)
1. Chrome me **render.com** kholo → **Get Started** / **Sign Up**.
2. **GitHub** se sign up karo (sabse easy — wahi account jo abhi banaya).
3. Render GitHub se permission maange toh **Authorize** kar do.

## Step 5 — Web Service banao
1. Render dashboard me upar **New** dabao → **Web Service**.
2. **Git Provider** me apni `zissu-downloader` repository select karo → **Connect**.
   (Repository na dikhe toh **Configure account** / GitHub permission me
   repository ko access de do.)
3. Ab form me ye bharo — bilkul aise hi:

   | Setting | Kya bharna hai |
   |---|---|
   | Name | `zissu-downloader` |
   | Region | **Singapore** |
   | Branch | `main` |
   | Runtime / Language | **Python 3** |
   | Build Command | `pip install -r requirements.txt` |
   | Start Command | `python server.py` |
   | Instance Type / Compute | **Free** |

   Root Directory khaali chhod do. Environment variables kuch nahi chahiye.
4. Neeche **Create Web Service** dabao.

## Step 6 — Live hone ka wait karo
- Render khud build karega, **2–5 minute** lag sakte hain. Page par logs chalte
  dikhenge, ghabrana mat.
- Jab upar **Live** likha aaye, tumhari website live hai:
  **https://zissu-downloader.onrender.com**
  (Agar ye naam pehle se kisi ne liya hoga toh Render naam ke peeche kuch
  akshar jod dega — asal link dashboard me upar dikhega, wahi use karna.)

## Step 7 — Test karo
1. Apna link Chrome me kholo.
2. Kisi **public** Instagram reel / Facebook video / TikTok video ka link
   paste karo → video preview aayega, uske niche Download button milega.
3. Sirf public videos chalenge. Private ya login wale video nahi chalenge.

---

## Ek zaroori baat — free wala server sota hai
- 15 minute tak koi website na khole toh free server **so jata hai**.
- Phir jo pehla banda kholega, use **~1 minute** loading dikhegi, phir website
  normal chalegi. Ye free plan ki limit hai, kharabi nahi.
- Mahine ke 750 free ghante milte hain — ek website ke liye kaafi hain.

## Agar kuch atke
- Build fail ho toh Render ke **Logs** ka screenshot Muse ko bhej do, main
  bata dunga kya theek karna hai.
- Baad me code badalna ho toh GitHub par file badlo — Render khud dobara
  deploy kar dega (auto-deploy on hai).
