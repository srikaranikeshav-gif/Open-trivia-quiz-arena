"""Open Trivia Quiz Arena - FastHTML app. Run: python main.py  ->  http://localhost:5001"""
from fasthtml.common import *
import json, random, time, uuid, html, io, urllib.request
from pathlib import Path
from xml.sax.saxutils import escape
from data import CATS, FALLBACK, SEED

DB = Path(__file__).parent / "store.json"
MODES = {"classic": ("Classic", "30 seconds per question"), "speed": ("Speed Run", "15 seconds per question"),
         "practice": ("Practice", "No timer")}
SECS = {"classic": 30, "speed": 15, "practice": 0}
QUIZ = {}  # quiz id -> questions (kept server-side so answers never reach the browser before submit)

app, rt = fast_app(static_path="static", hdrs=(
    Link(rel="preconnect", href="https://fonts.googleapis.com"),
    Link(rel="stylesheet", href="https://fonts.googleapis.com/css2?family=Sora:wght@500;700;800&family=Nunito:wght@400;600;700&display=swap"),
    Link(rel="stylesheet", href="/style.css"),
    Script("document.documentElement.dataset.theme=localStorage.qaTheme||'dark';document.documentElement.dataset.accent=localStorage.qaAccent||'purple'"),
    Script(src="/app.js", defer=True)))

# ---------- storage ----------
def games():
    try: return json.loads(DB.read_text())
    except Exception: return []

def save_game(g):
    gs = games(); gs.append(g); DB.write_text(json.dumps(gs))

def board():
    seed = [dict(id=f"seed{i}", name=n, cat=c, diff=d, score=s, acc=a, time=t, total=10, bot=True)
            for i, (n, c, d, s, a, t) in enumerate(SEED)]
    return seed + games()

# ---------- questions ----------
def build(cat, diff, n):
    """Fetch from Open Trivia DB (decoded + shuffled); fall back to the offline bank on any problem."""
    url = f"https://opentdb.com/api.php?amount={n}&type=multiple&category={CATS[cat]['tid']}"
    if diff != "any": url += f"&difficulty={diff}"
    try:
        with urllib.request.urlopen(url, timeout=6) as r: d = json.load(r)
        if d.get("response_code") == 0 and d.get("results"):
            out = []
            for q in d["results"]:
                a = html.unescape(q["correct_answer"])
                opts = [html.unescape(x) for x in q["incorrect_answers"]] + [a]
                random.shuffle(opts)
                out.append(dict(q=html.unescape(q["question"]), opts=opts, a=a, exp=f"The correct answer is {a}."))
            return out, "live"
    except Exception:
        pass
    pool = FALLBACK[cat][:]; random.shuffle(pool); out = []
    for q, a, wrong, exp in pool[:n]:
        opts = wrong + [a]; random.shuffle(opts)
        out.append(dict(q=q, opts=opts, a=a, exp=exp))
    return out, "offline"

def new_quiz(cat, diff, n, mode, name):
    qs, src = build(cat, diff, n)
    qid = uuid.uuid4().hex[:10]
    QUIZ[qid] = dict(cat=cat, diff=diff, n=n, mode=mode, name=name, qs=qs, src=src, done=False)
    return qid

# ---------- components ----------
def nav(active):
    links = [("/", "Home"), ("/categories", "Categories"), ("/leaderboard", "Leaderboard"), ("/about", "About")]
    return Header(A("Quiz Arena", href="/", cls="brand"),
                  Nav(*[A(t, href=h, cls="on" if t == active else "") for h, t in links]),
                  Div(Button("🔊", id="mute", cls="ic", title="Sound on/off"),
                      Button("🎨", id="accent", cls="ic", title="Change colour theme"),
                      Button("🌓", id="theme", cls="ic", title="Light/dark mode"), cls="tools"), cls="top")

def page(active, *c):
    return (Title("Open Trivia Quiz Arena"), Div(Div(), Div(), Div(), cls="bg"), nav(active), Main(*c, cls="wrap"),
            Footer("Open Trivia Quiz Arena · questions from Open Trivia DB · ", A("My history", href="/history")))

def cat_card(slug, **q):
    c = CATS[slug]
    qs = "&".join(f"{k}={v}" for k, v in q.items())
    return A(Span(c["icon"], cls="ci"), Div(H3(c["name"]), P(f"{c['count']} questions")),
             href=f"/settings/{slug}" + (f"?{qs}" if qs else ""), cls="cat", style=f"--k:{c['color']}")

def empty(icon, title, text, href="/categories", btn="Browse categories"):
    return Div(Div(icon, cls="big"), H2(title), P(text, cls="muted"), A(btn, href=href, cls="btn"), cls="glass empty")

def chips(name, opts, sel):
    return Div(*[Label(Input(type="radio", name=name, value=v, checked=(v == sel)), Span(t), cls="chip") for v, t in opts], cls="chips")

# ---------- pages ----------
@rt("/", methods=["get"])
def home():
    gs = board()
    stats = [(len(gs), "Quizzes played"), (sum(g.get("total", 10) for g in gs), "Questions answered"),
             (len({g["name"] for g in gs}), "Players"), (len(CATS), "Categories")]
    feat = [("Science Sprint", "science", "medium", 10, "Ten questions on how the world works."),
            ("Code Breakers", "computer", "hard", 10, "Hard questions for programmers."),
            ("Movie Marathon", "movies", "easy", 10, "Easy picks from the big screen.")]
    return page("Home",
        Section(Div(H1("Open Trivia Quiz Arena"), P("Pick a category, beat the clock, and see every right and wrong answer when you finish.", cls="lead"),
                    Div(A("Start Playing", href="/categories", cls="btn"), A("View leaderboard", href="/leaderboard", cls="btn ghost"), cls="row")),
                Div(P("Science", cls="muted"), H3("Which planet is known as the Red Planet?"),
                    Div(Div("Venus", Span("✕ Your answer"), cls="opt-demo bad"), Div("Mars", Span("✓ Correct"), cls="opt-demo ok"),
                        Div("Jupiter", cls="opt-demo"), Div("Mercury", cls="opt-demo")), cls="glass demo"), cls="hero"),
        Div(*[Div(Strong(f"{v:,}"), Span(t), cls="glass stat") for v, t in stats], cls="stats"),
        H2("Browse categories"), Div(*[cat_card(s) for s in list(CATS)[:5]], cls="grid"),
        P(A("See all 10 categories", href="/categories"), cls="more"),
        H2("Featured quizzes"),
        Div(*[A(H3(t), P(b, cls="muted"), Span(f"{d.title()} · {n} questions", cls="tag"), href=f"/settings/{s}?d={d}&n={n}",
                cls="feat", style=f"--k:{CATS[s]['color']}") for t, s, d, n, b in feat], cls="grid3"))

@rt("/categories", methods=["get"])
def categories():
    return page("Categories", H1("Choose a category"), P("Ten worlds of trivia. Pick one to set up your quiz.", cls="muted"),
                Div(*[cat_card(s) for s in CATS], cls="grid"))

@rt("/settings/{slug}", methods=["get"])
def settings(slug: str, d: str = "medium", n: int = 10, m: str = "classic"):
    if slug not in CATS: return page("Categories", empty("🧭", "Category not found", "That category doesn't exist."))
    c = CATS[slug]
    return page("Categories", Form(
        Div(Span(c["icon"], cls="ci"), H1(c["name"]), cls="row"), P("Set up your quiz, then start.", cls="muted"),
        Input(type="hidden", name="cat", value=slug),
        H3("Difficulty"), chips("diff", [("any", "Any"), ("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")], d),
        H3("Number of questions"), chips("n", [(str(x), str(x)) for x in (5, 10, 15, 20)], str(n)),
        H3("Quiz mode"), chips("mode", [(k, f"{v[0]} · {v[1]}") for k, v in MODES.items()], m),
        H3("Player name"), Input(name="name", id="name", placeholder="Your name", maxlength="20", required=True, cls="txt"),
        Div(Button("Start Quiz", cls="btn", id="startbtn"), A("Back", href="/categories", cls="btn ghost"), cls="row"),
        method="post", action="/start", cls="glass form", style=f"--k:{c['color']}"))

@rt("/start", methods=["post"])
def start(cat: str, diff: str, n: int, mode: str, name: str):
    if cat not in CATS or mode not in MODES: return RedirectResponse("/categories", 303)
    qid = new_quiz(cat, diff, max(1, min(n, 20)), mode, name.strip()[:20] or "Player")
    return RedirectResponse(f"/quiz/{qid}", 303)

@rt("/quiz/{qid}", methods=["get"])
def quiz(qid: str):
    z = QUIZ.get(qid)
    if not z: return page("Categories", empty("⏳", "Quiz not found", "This quiz has expired. Start a new one."))
    if z["done"]: return RedirectResponse(f"/results/{qid}", 303)
    c, n = CATS[z["cat"]], len(z["qs"])
    cards = [Section(P(c["name"], cls="muted"), H2(q["q"]),
                     Div(*[Label(Input(type="radio", name=f"q{i}", value=str(j)), Span("ABCD"[j], cls="key"), Span(o), cls="opt")
                           for j, o in enumerate(q["opts"])], cls="opts"), cls="qcard", hidden=(i > 0)) for i, q in enumerate(z["qs"])]
    note = P("Live questions from Open Trivia DB" if z["src"] == "live" else "Offline question set (Open Trivia DB was unreachable)", cls="muted small")
    return page("Categories", Form(
        Div(Span(id="qnum", cls="pill"), Span(id="answered", cls="muted small"),
            Span("--:--" if SECS[z["mode"]] else "No timer", id="timer", cls="pill timer"), cls="qtop"),
        Div(Div(id="bar"), cls="progress"), *cards,
        Div(Button("Previous", type="button", id="prev", cls="btn ghost"), Button("Next Question", type="button", id="next", cls="btn"),
            Button("Submit Quiz", type="button", id="finish", cls="btn go", hidden=True), cls="row between"),
        Input(type="hidden", name="elapsed", id="elapsed", value="0"), note,
        id="quizform", method="post", action=f"/submit/{qid}", data_limit=str(SECS[z["mode"]] * n), cls="glass quiz", style=f"--k:{c['color']}"))

@rt("/submit/{qid}", methods=["post"])
async def submit(qid: str, request):
    z = QUIZ.get(qid)
    if not z: return RedirectResponse("/categories", 303)
    if z["done"]: return RedirectResponse(f"/results/{qid}", 303)  # answers are locked after submission
    f = await request.form()
    det, cor, wr, un = [], 0, 0, 0
    for i, q in enumerate(z["qs"]):
        v = f.get(f"q{i}")
        yours = q["opts"][int(v)] if v and v.isdigit() and int(v) < len(q["opts"]) else None
        st = "UNANSWERED" if yours is None else ("CORRECT" if yours == q["a"] else "WRONG")
        cor += st == "CORRECT"; wr += st == "WRONG"; un += st == "UNANSWERED"
        det.append(dict(q=q["q"], yours=yours, a=q["a"], status=st, exp=q["exp"]))
    try: secs = max(0, int(f.get("elapsed", 0)))
    except ValueError: secs = 0
    total = len(det)
    save_game(dict(id=qid, name=z["name"], cat=z["cat"], diff=z["diff"], mode=z["mode"], n=total, total=total, correct=cor, wrong=wr,
                   un=un, score=cor * 100, acc=round(cor / total * 100), time=secs, ts=int(time.time()), det=det))
    z["done"] = True
    return RedirectResponse(f"/results/{qid}", 303)

def mmss(s): return f"{s // 60}:{s % 60:02d}"

def review(i, d):
    k = {"CORRECT": "ok", "WRONG": "bad", "UNANSWERED": "na"}[d["status"]]
    return Article(Div(Span(f"Question {i + 1}", cls="qn"), Span(d["status"], cls=f"badge {k}"), cls="rh"), H3(d["q"]),
                   Dl(Dt("Your Answer"), Dd(d["yours"] or "Not answered", cls=k), Dt("Correct Answer"), Dd(d["a"], cls="ok"),
                      Dt("Status"), Dd(d["status"], cls=k)), P("💡 ", d["exp"], cls="exp"), cls=f"rev {k}", data_s=d["status"])

@rt("/results/{gid}", methods=["get"])
def results(gid: str):
    g = next((x for x in games() if x["id"] == gid), None)
    if not g: return page("Categories", empty("📭", "No results here", "We couldn't find that quiz. Play one to see your results."))
    t = g["total"]; p1 = g["correct"] / t * 100; p2 = p1 + g["wrong"] / t * 100
    msg = ("Legendary run! You own this arena." if g["acc"] >= 90 else "Great job! You really know your stuff." if g["acc"] >= 70
           else "Solid effort. A little more practice and you'll climb the board." if g["acc"] >= 50 else "Good start. Review the answers below and try again.")
    cards = [("Total questions", t, ""), ("Correct", g["correct"], "ok"), ("Wrong", g["wrong"], "bad"), ("Unanswered", g["un"], "na"),
             ("Final score", g["score"], ""), ("Accuracy", f"{g['acc']}%", ""), ("Time taken", mmss(g["time"]), "")]
    c = CATS[g["cat"]]
    return page("Categories",
        Section(Div(Div(Div(f"{g['acc']}%", cls="inner"), cls="donut", style=f"background:conic-gradient(#22c55e 0 {p1}%,#ef4444 {p1}% {p2}%,#94a3b8 {p2}% 100%)"),
                    Div(P(f"{c['icon']} {c['name']} · {g['diff'].title()} · {g['name']}", cls="muted"), H1(msg),
                        Div(Form(Button("Retake Quiz", cls="btn"), method="post", action=f"/retake/{gid}"),
                            A("Try Another Category", href="/categories", cls="btn ghost"), A("Back to Home", href="/", cls="btn ghost"),
                            A("Download PDF", href=f"/pdf/{gid}", cls="btn ghost"), cls="row")), cls="row top2"), cls="glass hero2"),
        Div(*[Div(Strong(str(v)), Span(l), cls=f"glass stat {k}") for l, v, k in cards], cls="stats s7"),
        H2("Review All Answers"),
        Div(*[Button(l, cls="chipb" + (" on" if l == "All" else ""), data_f=l.upper()) for l in ("All", "Correct", "Wrong", "Unanswered")], cls="row", id="filters"),
        Div(*[review(i, d) for i, d in enumerate(g["det"])], id="reviews"),
        Div(id="gsave", data_game=json.dumps({k: g[k] for k in ("id", "name", "cat", "diff", "mode", "total", "correct", "wrong", "un", "score", "acc", "time", "ts")})))

@rt("/retake/{gid}", methods=["post"])
def retake(gid: str):
    g = next((x for x in games() if x["id"] == gid), None)
    if not g: return RedirectResponse("/categories", 303)
    return RedirectResponse(f"/quiz/{new_quiz(g['cat'], g['diff'], g['total'], g['mode'], g['name'])}", 303)

@rt("/pdf/{gid}", methods=["get"])
def pdf(gid: str):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    g = next((x for x in games() if x["id"] == gid), None)
    if not g: return RedirectResponse("/categories", 303)
    s, buf = getSampleStyleSheet(), io.BytesIO()
    col = {"CORRECT": "#15803d", "WRONG": "#b91c1c", "UNANSWERED": "#64748b"}
    out = [Paragraph("Open Trivia Quiz Arena - Results", s["Title"]),
           Paragraph(escape(f"{g['name']} · {CATS[g['cat']]['name']} · {g['diff'].title()}"), s["Normal"]),
           Paragraph(f"Score {g['score']} · Accuracy {g['acc']}% · Correct {g['correct']} · Wrong {g['wrong']} · Unanswered {g['un']} · Time {mmss(g['time'])}", s["Normal"]), Spacer(1, 14)]
    for i, d in enumerate(g["det"]):
        out += [Paragraph(f"<b>Q{i + 1}. {escape(d['q'])}</b>", s["Normal"]), Paragraph(f"Your Answer: {escape(d['yours'] or 'Not answered')}", s["Normal"]),
                Paragraph(f"Correct Answer: {escape(d['a'])}", s["Normal"]),
                Paragraph(f"Status: <font color='{col[d['status']]}'><b>{d['status']}</b></font>", s["Normal"]),
                Paragraph(f"<i>{escape(d['exp'])}</i>", s["Normal"]), Spacer(1, 10)]
    SimpleDocTemplate(buf, pagesize=A4).build(out)
    return Response(buf.getvalue(), media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=quiz-results-{gid}.pdf"})

@rt("/leaderboard", methods=["get"])
def leaderboard(c: str = "all", d: str = "all"):
    rows = [g for g in board() if (c == "all" or g["cat"] == c) and (d == "all" or g["diff"] == d)]
    rows.sort(key=lambda g: (-g["score"], -g["acc"], g["time"]))
    def sel(name, opts, cur): return Select(*[Option(t, value=v, selected=(v == cur)) for v, t in opts], name=name, onchange="this.form.submit()", cls="txt")
    filt = Form(sel("c", [("all", "All categories")] + [(k, v["name"]) for k, v in CATS.items()], c),
                sel("d", [("all", "All difficulties"), ("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")], d), method="get", cls="row")
    def row(i, g, big=False):
        return Div(Span(["🥇", "🥈", "🥉"][i] if i < 3 else f"#{i + 1}", cls="rank"), Div(Strong(g["name"] + (" 🤖" if g.get("bot") else "")),
                   Span(f"{CATS[g['cat']]['name']} · {g['diff'].title()} · {mmss(g['time'])}", cls="muted small")), Span(f"{g['score']}", cls="pts"),
                   cls=f"glass rankc r{i + 1 if i < 3 else 0}")
    body = Div(*[row(i, g) for i, g in enumerate(rows[:20])], cls="ranks") if rows else empty("🏆", "No scores yet", "No one has played this combination yet. Be the first.")
    return page("Leaderboard", H1("Leaderboard"), P("Top scores across the arena. 🤖 marks demo players.", cls="muted"), filt, body)

@rt("/history", methods=["get"])
def history():
    return page("Home", H1("My history"), P("Saved in this browser.", cls="muted"), Div(id="hist"),
                empty("🕹️", "No games yet", "Finish a quiz and it shows up here.", btn="Start Playing"))

@rt("/about", methods=["get"])
def about():
    return page("About", H1("About the Arena"), Div(
        Div(H3("How it works"), P("Choose a category, set difficulty, question count and mode, then answer one question at a time. Submit to lock your answers."), cls="glass pad"),
        Div(H3("Every answer revealed"), P("Your results list each question with your answer, the correct answer, a clear status and a short explanation."), cls="glass pad"),
        Div(H3("Real questions"), P("Questions come from the Open Trivia Database. If it is unreachable, an offline question set keeps the game running."), cls="glass pad"), cls="grid3"))

if __name__ == "__main__": serve(port=5001)
