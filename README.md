<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo-dark.svg">
  <img src="docs/assets/logo-light.svg" alt="Urban Gardening Assistant" width="520">
</picture>

<p><b>A free helper for people who grow food at home.</b><br>
Tell it how much room and money you have. It plans what to plant this season,<br>
helps you sort out sick plants, and shows which plants grow well side by side.</p>

<img src="docs/assets/badge-django.svg" alt="Built with Django 5.2">
<img src="docs/assets/badge-python.svg" alt="Python 3.10 or later">
<img src="docs/assets/badge-devices.svg" alt="Works on phone and desktop">
<img src="docs/assets/badge-tests.svg" alt="30 tests passing">
<img src="docs/assets/badge-nokey.svg" alt="No API key needed">
<img src="docs/assets/badge-deploy.svg" alt="Deploys on PythonAnywhere">

<p>
<a href="#why-urban-gardening-assistant">Why</a> &nbsp;&middot;&nbsp;
<a href="#what-it-does">What it does</a> &nbsp;&middot;&nbsp;
<a href="#quick-start">Quick start</a> &nbsp;&middot;&nbsp;
<a href="#a-look-inside">A look inside</a> &nbsp;&middot;&nbsp;
<a href="#for-developers">For developers</a> &nbsp;&middot;&nbsp;
<a href="#credits">Credits</a>
</p>

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/demo-dark.svg">
  <img src="docs/assets/demo-light.svg" alt="The crop planner turning 30 square metres, a 150 dollar budget and a winter season into a plan of lemon, spinach and radish that feeds four people for 78 days" width="880">
</picture>

</div>

<br>

## <img src="docs/assets/icons/question.svg" width="22" align="top"> What is Urban Gardening Assistant?

Urban Gardening Assistant is a website for people who grow food on a balcony, a rooftop or a small yard. It answers the three questions every home grower has: **what should I plant**, **what is wrong with my plant**, and **what can I plant next to it**.

The crop planner is the heart of it. Enter your space, your budget and the season, and it picks the mix of crops that gives your household the most food. It tells you how many days of healthy eating that harvest gives your family, what is holding the plan back, and what a little more space or money would add.

> [!NOTE]
> This is the updated version of Urban Gardening Assistant and replaces the earlier repository of the project. It adds a new crop planner that finds the best possible plan, a redesigned site that works on phones, and security fixes.

> [!TIP]
> All three tools are free and work without an account. An account only saves your details for next time.

<br>

## <img src="docs/assets/icons/target.svg" width="22" align="top"> Why Urban Gardening Assistant?

Most gardening advice is written for big gardens and farms. Small spaces need something different: a plan that fits the room and the money you actually have.

| | General gardening advice | Urban Gardening Assistant |
|---|---|---|
| <img src="docs/assets/icons/scale.svg" width="18" align="top"> **Fits your space** | "Plant tomatoes in spring." The same tip for everyone. | A plan worked out for your square metres and your budget. |
| <img src="docs/assets/icons/check.svg" width="18" align="top"> **Best possible plan** | You guess and hope it works out. | No other mix of crops gives you more food with what you have. |
| <img src="docs/assets/icons/heart.svg" width="18" align="top"> **Feeds your family** | Counts kilograms, not meals. | Shows how many days of healthy eating the harvest gives your household. |
| <img src="docs/assets/icons/chart.svg" width="18" align="top"> **Shows what to change** | Little help with what to try next. | Tells you what limits the plan, and how much more food a bit more space or money would add. |
| <img src="docs/assets/icons/drop.svg" width="18" align="top"> **Fits your life** | Assumes you can water every day. | Plans for the water you can give, and for how many different crops you want. |
| <img src="docs/assets/icons/phone.svg" width="18" align="top"> **Easy to use** | Long articles to read through. | Short answers on any phone or computer, with nothing to install. |

<br>

## <img src="docs/assets/icons/sprout.svg" width="22" align="top"> What it does

| | Tool | What you get |
|---|---|---|
| <img src="docs/assets/icons/sprout.svg" width="22"> | **Crop planner** | The best mix of crops for your space, budget and season, with the space, cost, water and harvest of each. Also how many days of healthy eating it gives your household, what limits the plan, and what more space or money would add. Under **More options** you can set the number of people, the water you can give, how many different crops you want, and whether to plan for the most food or for a healthy diet. |
| <img src="docs/assets/icons/bug.svg" width="22"> | **Pest guide** | Pick what you see on the plant, such as yellow leaves or holes in leaves, or type it in. You get the likely problem, what to do about it, and how serious it is. |
| <img src="docs/assets/icons/pair.svg" width="22"> | **Companion planting** | Name a crop to see the plants that help it and the ones to keep in another bed or pot. The planner can also keep apart plants that do not grow well together. |
| <img src="docs/assets/icons/account.svg" width="22"> | **My garden** <sub>optional</sub> | A free account with your name and phone number. It gives you your own home page with every tool one tap away. |

<br>

## <img src="docs/assets/icons/rocket.svg" width="22" align="top"> Quick start

1. **Open the site** and choose **Crop planner**.
2. **Enter your space and budget.** Measure the area you can plant: a 3 m by 4 m balcony is 12 m². The budget is what you can spend on seeds, seedlings and soil for the season.
3. **Pick the season** and press **Make my plan**.
4. **Read your plan.** Each crop shows its space, cost and harvest. Below it you see the days of healthy eating for your household, what limits the plan, and which crops grow well together.

> [!TIP]
> Open **More options** to set how many people you grow for and how much water you can give. Plans for little water choose crops that cope with dry soil.

<br>

## <img src="docs/assets/icons/palette.svg" width="22" align="top"> A look inside

<table>
<tr>
<td width="50%"><img src="docs/screens/home.png" alt="Urban Gardening Assistant home page"><p align="center"><sub>Home page, with an example plan</sub></p></td>
<td width="50%"><img src="docs/screens/pests.png" alt="The pest guide showing the likely problem for yellow leaves"><p align="center"><sub>Pest guide: the likely problem, what to do and how serious it is</sub></p></td>
</tr>
<tr>
<td width="50%"><img src="docs/screens/planner.png" alt="A finished winter plan with three crops, days of healthy eating and what limits the plan"><p align="center"><sub>Crop planner: a finished winter plan</sub></p></td>
<td width="50%"><img src="docs/screens/neighbours.png" alt="Companion planting results for tomato"><p align="center"><sub>Companion planting for tomato</sub><br><br></p><img src="docs/screens/mobile.png" alt="Home page on a phone" width="240"><p align="center"><sub>Every page works on a phone</sub></p></td>
</tr>
</table>

<br>

---

<br>

## <img src="docs/assets/icons/code.svg" width="22" align="top"> For developers

Everything below is for people who run, change or deploy the project.

### Architecture

```mermaid
flowchart LR
  subgraph Browser
    UI["templates/ + static/<br>garden.css, garden.js"]
  end
  subgraph Django
    A["assistant<br>pages"]
    U["users<br>accounts, log-in"]
    CS["crop_scheduling<br>planner.py"]
    PC["pest_control<br>pest_data.csv"]
    CP["companion_planting<br>excel/companion_data.xlsx"]
  end
  DB[("SQLite<br>accounts only")]
  UI -- "pages and forms" --> A
  UI -- "log-in, sign-up" --> U --> DB
  UI -- "GET /api/get-crop-schedule/" --> CS
  UI -- "GET /pest-control/chatbot/" --> PC
  UI -- "GET /companion_planting/get_companion_plants/" --> CP
  CS -- "keep-apart pairs" --> CP
```

| Path | Role |
|---|---|
| `assistant/` | Public pages (home, about, contact, privacy), the tool pages and **My garden**. |
| `users/` | The `Farmer` account model, sign-up, log-in and log-out, edit details. `users/auth.py` holds the session helpers, the `farmer_required` decorator and the log-in lockout. |
| `crop_scheduling/planner.py` | The crop planner. No Django imports, so it can be tested and reused on its own. |
| `crop_scheduling/data/crops_data.csv` | Crop data: season, space, cost, yield and water need. |
| `crop_scheduling/genetic_algorithm.py` | The original planner, kept for comparison. |
| `crop_scheduling/management/commands/compare_planners.py` | Compares the two planners on random gardens. |
| `pest_control/` | Pest guide and its data in `pest_data.csv`. |
| `companion_planting/` | Companion data and lookups. `companion_pairs()` also feeds the planner. |
| `templates/`, `static/` | Shared layout, `garden.css` and `garden.js`. The only outside service is Google Fonts. No outside scripts or trackers. |
| `docs/` | README artwork and screenshots. `docs/make_assets.py` rebuilds the artwork. |

### How the planner works

`planner.solve()` is an exact branch-and-bound search over a bounded knapsack with two limits, space and budget. Each crop can take 0 to 3 beds. The upper bound at each node is the smaller of two fractional-knapsack bounds, one by space and one by cost. Pairs that grow badly together are constraints, and so is a minimum number of different crops. If the search ever hits its safety limit of 400,000 nodes, the answer is still returned but marked as not proven.

On top of the plan, `make_plan()` adds:

- **Limit explanation.** Whether space, budget, both, or the 3-bed cap stops the plan from growing.
- **What-ifs.** The plan solved again with 25% more space and 25% more budget, each exactly.
- **Days of healthy eating.** Harvest converted with the WHO target of 400 g of fruit and vegetables per person per day. Starchy roots (potato, sweet potato) do not count, as in the WHO guidance.
- **Healthy diet goal**, the default. Plans for kilograms that count toward the WHO target instead of raw kilograms, so the planner does not fill the space with sweet potato.
- **Water and variety filters**, and companion advice with a note that the evidence for companion planting varies.

The solver matched a brute-force search on 300 random gardens, and the slowest of them took 0.03 s.

<details>
<summary><b>Exact planner against the original genetic algorithm</b></summary>
<br>

```bash
python manage.py compare_planners --cases 1000 --seed 42
```

The genetic algorithm always picks exactly 5 beds, so it is compared with the best plan of at most 5 beds, and with the full site planner.

| On 1,000 random gardens (seed 42) | Result |
|---|---|
| Genetic algorithm plans that do not fit the space or budget | 25.1% |
| Plans that fit but miss the best 5-bed plan | 100% (749 of 749) |
| Harvest lost against the best 5-bed plan | 59.0% mean, 55.6% median |
| Extra harvest from the site planner | +100.5% mean, +77.3% median |
| Time per plan | 1.1 ms genetic algorithm, 0.3 ms exact |

Seed 7 gives the same picture: 26.9% of plans do not fit, and the site planner gives 102.3% more harvest on average.

</details>

### Run and test locally

```bash
python -m venv venv
venv\Scripts\activate              # macOS or Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env             # macOS or Linux: cp .env.example .env
```

Open `.env`, set `DJANGO_DEBUG=True` and a new `DJANGO_SECRET_KEY`. Make one with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Then:

```bash
python manage.py migrate
python manage.py runserver         # open http://127.0.0.1:8000
python manage.py test              # 30 tests
```

The tests cover sign-up, log-in, lockout and log-out, the planner (checked against brute force), the API's answers to bad input, the pest guide and every page.

### Settings

Every secret comes from the `.env` file next to `manage.py`, which is never committed. `.env.example` lists them all.

| Setting | Meaning |
|---|---|
| `DJANGO_SECRET_KEY` | Required. A long random string, different on every machine. |
| `DJANGO_DEBUG` | `True` only on your own computer. |
| `DJANGO_ALLOWED_HOSTS` | The site's host names, for example `yourname.pythonanywhere.com`. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | The site's full address, for example `https://yourname.pythonanywhere.com`. |
| `DJANGO_SECURE_SSL_REDIRECT`, `DJANGO_SECURE_HSTS_SECONDS` | HTTPS options for the live site. |
| `DJANGO_SECURE_PROXY_SSL_HEADER` | `True` on hosts with a proxy in front of Django (Render, Railway). Not on PythonAnywhere. |
| `OPENWEATHER_API_KEY` | Optional. Only for the weather helper in `crop_scheduling/utils.py`, which no page uses yet. |

### Deploy on PythonAnywhere

PythonAnywhere's free plan keeps the SQLite file between restarts, so accounts are not lost.

1. Make a free account at pythonanywhere.com and open a **Bash console**.
2. Get the code and install it:
   ```bash
   git clone https://github.com/YOUR-NAME/Urban-Gardening-Assistant_Version-2.0.git
   cd Urban-Gardening-Assistant_Version-2.0
   python3.13 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Make the `.env` file with `nano .env`:
   ```ini
   DJANGO_SECRET_KEY=paste-a-new-random-key-here
   DJANGO_DEBUG=False
   DJANGO_ALLOWED_HOSTS=yourname.pythonanywhere.com
   DJANGO_CSRF_TRUSTED_ORIGINS=https://yourname.pythonanywhere.com
   ```
4. Create the database and collect the styles:
   ```bash
   python manage.py migrate
   python manage.py collectstatic
   ```
5. **Web** tab: **Add a new web app**, **Manual configuration**, Python 3.13. Then set:
   - **Source code:** `/home/yourname/Urban-Gardening-Assistant_Version-2.0`
   - **Virtualenv:** `/home/yourname/Urban-Gardening-Assistant_Version-2.0/venv`
   - **Static files:** URL `/static/`, directory `/home/yourname/Urban-Gardening-Assistant_Version-2.0/staticfiles`
   - **Force HTTPS:** on
6. Open the **WSGI configuration file** link, delete everything in it and paste:
   ```python
   import os, sys
   path = "/home/yourname/Urban-Gardening-Assistant_Version-2.0"
   if path not in sys.path:
       sys.path.insert(0, path)
   os.environ["DJANGO_SETTINGS_MODULE"] = "smart_farming_assistant.settings"
   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```
7. Press **Reload** and open `https://yourname.pythonanywhere.com`.

To update the live site later: `git pull`, then `python manage.py migrate` and `python manage.py collectstatic` in the console, then **Reload**.

> [!IMPORTANT]
> Never upload `.env`, `db.sqlite3` or the `venv` folder. `.gitignore` already leaves them out. `db.sqlite3` holds your users' phone numbers and passwords.

### Security model

- **Secrets.** Nothing secret is in the code. The secret key and any API key live in `.env`, which `.gitignore` leaves out.
- **Passwords.** Stored with Django's password hashing and checked with Django's password rules (minimum length, common passwords, all-number passwords).
- **Log-in.** The session id is renewed at log-in and cleared at log-out. Log-out only works by POST, so a link on another site cannot log you out. After 5 failed tries for one phone number, or 20 from one address, log-in waits 15 minutes. Unknown numbers take as long to check as real ones, so nobody can find out which numbers have accounts. Redirects after log-in only go to pages on the same site.
- **Input.** Every tool checks its input and answers bad input with a clear error, never a crash. The planner accepts space from 1 to 1,000 m², a budget from 1 to 100,000 and 1 to 20 people.
- **Browser.** CSRF protection on every form, `X-Frame-Options: DENY`, HttpOnly session cookies that last 14 days, and HTTPS settings ready for the live site.
- **Data.** Only account details are stored. Tool inputs and answers are never saved.

### Known limits

- Yields, costs and water needs are typical values for a whole season. A real harvest depends on sun, soil, pots and care.
- The pest guide matches the signs you choose with a fixed list of common problems. It does not look at photos.
- Companion planting is traditional advice, and the research behind it is mixed. The site says so wherever it gives the advice.
- Days of healthy eating count fruit and vegetables only, not a full diet.

### Roadmap

Saved plans in **My garden**, local crop data for more regions and currencies, reminders for sowing and harvest, and photo-based pest checks.

<br>

---

<br>

## <img src="docs/assets/icons/user.svg" width="22" align="top"> Credits

<table>
<tr>
<td>

**Mahfuza Maisha**<br>
<sub>Researcher and Research Mentor &middot; Creator of Urban Gardening Assistant</sub>

Starts from a real problem and follows it into whatever field the solution needs.

<a href="https://mahfuza-maisha-portfolio.netlify.app/">Portfolio</a> &nbsp;&middot;&nbsp;
<a href="https://github.com/C221213-Maisha">GitHub</a> &nbsp;&middot;&nbsp;
<a href="https://linkedin.com/in/mahfuza-maisha">LinkedIn</a> &nbsp;&middot;&nbsp;
<a href="https://scholar.google.com/citations?user=zTnZHBQAAAAJ&amp;hl=en">Google Scholar</a> &nbsp;&middot;&nbsp;
<a href="https://orcid.org/0009-0001-7309-5771">ORCID</a>

</td>
</tr>
</table>

<div align="center">
<br>
<img src="docs/assets/icons/sprout.svg" width="16" align="top"> <sub>Urban Gardening Assistant gives guidance, not guarantees. Check local advice for your climate and season.</sub>
</div>
