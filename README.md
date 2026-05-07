# Hustler — Python Backend (revised)

## Mga files (4 lang lahat)

1. **`app.py`** — Flask backend (auth, persistent state, SQLite)
2. **`build_html.py`** — One-time build script (kunin ang original `index.html`
   mo at i-patch para may chiz, real-auth, at persistence)
3. **`requirements.txt`** — dependencies (Flask lang)
4. **`README.md`** — this file

> Mag-aauto-create ang `templates/index.html` (mula sa build script) at
> `hustler.db` (mula sa unang takbo ng app).

---

## Ano ang gagawin mo (step-by-step)

### Step 1 — Ilagay sa isang folder
Lagyan mo ng isang folder (kahit saan, pwede sa Desktop) at ilagay sa loob:
- `app.py`
- `build_html.py`
- `requirements.txt`
- `README.md`
- **`index.html`** ← ang ORIGINAL na file mo (yung huling inupload mo;
  yung galing sa Hustler na may 3927 lines)

```
hustler/
├── app.py
├── build_html.py
├── requirements.txt
├── README.md
└── index.html         <-- yung original mo, ilagay dito
```

### Step 2 — Install Flask
Buksan ang terminal / command prompt sa folder, tapos:
```
pip install -r requirements.txt
```

### Step 3 — I-build ang frontend
Pagsasamahin ng script ang patches (chiz, real auth, persistence) sa
original mong `index.html`, then ile-lagay sa `templates/index.html`:
```
python build_html.py
```
Ipapakita niya: `Wrote ~204000 chars to .../templates/index.html`

> Isang beses lang ito kailangan tumakbo. Pero kapag nag-edit ka sa
> orig na `index.html`, balikan mo lang `python build_html.py`.

### Step 4 — Patakbuhin ang server
```
python app.py
```
Bukas ang browser sa: **http://127.0.0.1:5000**

---

## Login

**Default seeded account** (auto-created sa unang takbo):
- Email: `chiz@hustler.io`
- Password: `chiz1234`

**O kaya, sign-up sa UI** ng bagong acc — totoong masasave ito sa SQLite
(`hustler.db`). Susunod mong login, pwede mo nang gamitin ang creds na yun.

---

## Ano ang inayos / nagana

### 1) Ang owner lang ay "chiz"
- Sa state.userName / userInitials, default = chiz / CH (yung user ng
  account).
- Pero ang gig posters (Juan M., Sam R., Mia C., Kim L., Diego P.,
  Eva V., Rex L., Nica F., Ben T.), clients (Maria Santos, TechStart PH,
  Juana D., Jay Cruz, Nina Gomez, RetailCo Inc), employers (TechStart
  Philippines, Creative Studio MNL, ShopNow PH, FoodDeliver Express,
  DataFlow Analytics, Brew & Co. Cafes), inbox senders, at reviewers ay
  nanatiling diverse — ibang tao 'yan, hindi ang user.

### 2) Real authentication
- **Mali ang password / walang acc?** Hindi ka makakapasok. Toast:
  "No account with that email" o "Wrong password".
- **Signup gumagawa ng acc** sa SQLite (passwords hashed with PBKDF2-
  SHA256, 100k iterations, per-user random salt).
- **Walang valid acc = walang access.** Kapag walang session, papasok
  ka sa login page. Hindi ka pwedeng pumasok kung walang record sa DB.

### 3) Persistence (tab switch / refresh)
Sine-save sa **localStorage** (instant) at sa **SQLite via `/api/state`**:
section, tab, quiz answers, availability cells, selected role, connected
platforms, tutorial progress, filter / view toggles. Sa bawat page load,
fina-fetch ang state sa `/api/me` para bumalik ka sa parehong section/tab.

---

## API Endpoints (kung interesado)

| Method | Path                | Description                               |
|--------|---------------------|-------------------------------------------|
| GET    | `/`                 | Serves index.html                         |
| POST   | `/api/signup`       | Create account (rejects duplicate email)  |
| POST   | `/api/login`        | Login (rejects wrong creds / no-such-user)|
| POST   | `/api/logout`       | Clear session                             |
| GET    | `/api/me`           | Current user + saved state                |
| GET    | `/api/state`        | Saved state                               |
| POST   | `/api/state`        | Replace state                             |
| POST   | `/api/state/patch`  | Partial-merge state                       |
| POST   | `/api/quiz`         | Submit quiz answers, returns user type    |

### Login error codes
- `missing_fields` — empty email / password
- `no_such_user`   — walang acc na may ganitong email
- `wrong_password` — mali ang password
- `email_exists`   — (signup) acc exists na
- `invalid_email`  — masamang email format
- `weak_password`  — < 8 chars

---

## Reset (kung gusto magsimula ulit)
Burahin lang ang `hustler.db`:
```
del hustler.db        (Windows)
rm hustler.db         (Mac/Linux)
```
Pagkapatakbo ulit ng `python app.py`, fresh DB ulit, may seeded chiz acc.
