import pygame
import sys
import os
import math
import random
import time
import subprocess
import ctypes

try:
    import cv2
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False

pygame.init()
pygame.mixer.init()

VIDEO_FILE = "heartbreak.mp4"

# Fixed window — everything calculated to fit this exactly
W, H = 580, 520
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("* SHUTDOWN TIMER")
clock = pygame.time.Clock()

# ── Windows focus API ─────────────────────────────────────────────────────────
HWND_TOPMOST   = -1
HWND_NOTOPMOST = -2
SWP_NOMOVE     = 0x0002
SWP_NOSIZE     = 0x0001

def force_foreground():
    try:
        hwnd    = pygame.display.get_wm_info()["window"]
        u32     = ctypes.windll.user32
        fg_hwnd = u32.GetForegroundWindow()
        fg_tid  = u32.GetWindowThreadProcessId(fg_hwnd, None)
        my_tid  = ctypes.windll.kernel32.GetCurrentThreadId()
        u32.AttachThreadInput(fg_tid, my_tid, True)
        u32.AllowSetForegroundWindow(-1)
        u32.ShowWindow(hwnd, 9)
        u32.ShowWindow(hwnd, 5)
        u32.SetWindowPos(hwnd, HWND_TOPMOST, 0,0,0,0, SWP_NOMOVE|SWP_NOSIZE)
        u32.SetForegroundWindow(hwnd)
        u32.BringWindowToTop(hwnd)
        u32.SetFocus(hwnd)
        u32.SetActiveWindow(hwnd)
        u32.AttachThreadInput(fg_tid, my_tid, False)
        u32.SetWindowPos(hwnd, HWND_NOTOPMOST, 0,0,0,0, SWP_NOMOVE|SWP_NOSIZE)
    except Exception:
        pass

def force_fullscreen_foreground():
    try:
        hwnd    = pygame.display.get_wm_info()["window"]
        u32     = ctypes.windll.user32
        fg_hwnd = u32.GetForegroundWindow()
        fg_tid  = u32.GetWindowThreadProcessId(fg_hwnd, None)
        my_tid  = ctypes.windll.kernel32.GetCurrentThreadId()
        u32.AttachThreadInput(fg_tid, my_tid, True)
        u32.AllowSetForegroundWindow(-1)
        u32.ShowWindow(hwnd, 9)
        u32.SetWindowPos(hwnd, HWND_TOPMOST, 0,0,0,0, SWP_NOMOVE|SWP_NOSIZE)
        u32.SetForegroundWindow(hwnd)
        u32.BringWindowToTop(hwnd)
        u32.SetFocus(hwnd)
        u32.AttachThreadInput(fg_tid, my_tid, False)
    except Exception:
        pass

def unpin_topmost():
    try:
        hwnd = pygame.display.get_wm_info()["window"]
        ctypes.windll.user32.SetWindowPos(
            hwnd, HWND_NOTOPMOST, 0,0,0,0, SWP_NOMOVE|SWP_NOSIZE)
    except Exception:
        pass

# ── Assets ────────────────────────────────────────────────────────────────────
def get_base_dir():
    """Works both as .py and as PyInstaller .exe (files extracted to _MEIPASS)."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS          # PyInstaller temp folder
    return os.path.dirname(os.path.abspath(__file__))

def get_asset_path(filename):
    for p in [
        os.path.join(get_base_dir(), filename),                          # inside .exe / next to .py
        os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), filename),  # next to .exe
        os.path.join(os.getcwd(), filename),                             # cwd fallback
    ]:
        if os.path.isfile(p): return p
    return None

def get_video_path(): return get_asset_path(VIDEO_FILE)

def apply_icon():
    p = get_asset_path("heart.ico")
    if p:
        try: pygame.display.set_icon(pygame.image.load(p))
        except Exception: pass
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "undertale.shutdown.timer.v4")
    except Exception: pass

apply_icon()

# ── Fonts ─────────────────────────────────────────────────────────────────────
def load_font(size):
    for name in ["Courier New", "Courier", "monospace"]:
        try: return pygame.font.SysFont(name, size, bold=True)
        except Exception: pass
    return pygame.font.Font(None, size)

F_SM  = load_font(13)
F_MED = load_font(16)
F_LG  = load_font(20)
F_XL  = load_font(36)
F_BTN = load_font(18)

# ── Palette ───────────────────────────────────────────────────────────────────
BLACK  = (  0,   0,   0)
WHITE  = (255, 255, 255)
YELLOW = (255, 255,   0)
ORANGE = (255, 160,   0)
RED    = (255,  50,  50)
GREEN  = ( 50, 255,  80)
GRAY   = (130, 130, 130)
DGRAY  = ( 45,  45,  45)
HEART  = (255,   0,   0)
DKRED  = (110,  20,  20)
PURPLE = (170,  90, 255)

# ── Quotes ────────────────────────────────────────────────────────────────────
QUOTES_IDLE = [
    "* The timer awaits. No pressure. Well, a little.",
    "* FLOWEY: Why are you just SITTING there??",
    "* Your PC won't shut itself off. Actually it will.",
    "* SANS: hey buddy. set a timer. go touch grass.",
    "* TORIEL: Please be careful with the time, my child.",
    "* PAPYRUS: HUMAN! WHAT ARE YOU WAITING FOR?!",
    "* The void stares back. It also has a bedtime.",
    "* UNDYNE: LESS STARING, MORE CLICKING, PUNK!",
    "* ALPHYS: S-sorry... did I interrupt? N-no? O-ok.",
    "* METTATON: Darling, your screen time is CRIMINAL.",
    "* SANS: i'd make a timer joke but it wouldn't be timely.",
    "* (You wonder if the timer judges you. It does.)",
    "* SANS: you should really get some sleep, buddy.",
    "* BURGERPANTS: just... set... the timer... please.",
]
QUOTES_RUN = [
    "* Time flows like a river... into a drain.",
    "* SANS: heya. enjoying your last few minutes?",
    "* PAPYRUS: THE GREAT PAPYRUS WILL WITNESS YOUR DOOM!",
    "* FLOWEY: Tick tock, you absolute FOOL. Hee hee!",
    "* ALPHYS: T-the timer is... it's actually working!!",
    "* UNDYNE: FIGHT! FIGHT THE PASSAGE OF TIME!",
    "* METTATON: Every second wasted is a crime against STYLE.",
    "* TORIEL: I made snail pie. You have time. Not much.",
    "* SANS: y'know, time is relative. your shutdown isn't.",
    "* (You are filled with DETERMINATION and mild panic.)",
    "* BURGERPANTS: Every second feels like this job. Forever.",
    "* GASTER: . . . . . . . . .",
    "* The seconds laugh as they leave. How rude.",
    "* SANS: knock knock. time. time who? exactly.",
    "* PAPYRUS: I CAN FEEL THE SECONDS SLIPPING AWAY!!!",
    "* UNDYNE: YOU CALL THAT PRODUCTIVITY?! PATHETIC!",
    "* METTATON: The clock is ticking, and so am I. Darling.",
]
QUOTES_DANGER = [
    "* But nobody came... to save you from bedtime.",
    "* SANS: welp. it was nice knowing ya, buddy.",
    "* It's a beautiful day outside. Too bad you're done.",
    "* FLOWEY: You IDIOT! Almost out of time! HA HA HA!",
    "* PAPYRUS: NYEH! I CAN HEAR THE CLOCK FROM HERE!",
    "* UNDYNE: Don't you DARE give up! Also you're cooked.",
    "* WARNING: Dignity levels approaching zero.",
    "* ALPHYS: Oh no oh no oh no oh no oh no—",
    "* METTATON: The ratings are going DOWN, darling. Bye!",
    "* SANS: i'd tell you a joke but we're out of time.",
    "* TORIEL: Oh dear... the timer is almost... oh my.",
    "* (Your SOUL trembles. Your Wi-Fi does not care.)",
    "* The end approaches. It brought snacks.",
    "* FLOWEY: you're gonna have a bad time. no wait—",
]
QUOTES_DONE = [
    "* FLOWEY: Howdy! Time's up, idiot! Hee hee hee!",
    "* PAPYRUS: NYEH HEH HEH! YOUR SESSION IS OVER!",
    "* SANS: and that's all she wrote. get some sleep.",
    "* UNDYNE: YOUR TIME IS UP! JUST LIKE YOUR EXCUSES!",
    "* METTATON: And THAT, darlings, is a wrap! Ciao!",
    "* TORIEL: Time to rest, my child. I insist.",
    "* (The timer has claimed another victim.)",
]

# ── State ─────────────────────────────────────────────────────────────────────
state = {
    "total": 0, "remain": 0,
    "running": False, "paused": False, "done": False,
    "last_tick": 0,
    "dialog": QUOTES_IDLE[0],
    "dialog_timer": 0, "dialog_idx": 0,
    "dialog_quotes": QUOTES_IDLE,
    "blink": True,  "blink_timer": 0,
    "danger_flash": True, "danger_timer": 0,
    "shutdown_overlay": False, "shutdown_cd": 5, "shutdown_last": 0,
    "timesup_overlay": False,
    "shutdown_enabled": True,
    "jumpscare_enabled": True,
    "input_h": 0, "input_m": 30, "input_s": 0,
    "active_field": None, "input_buf": "",
    "stars": [(random.randint(0,W), random.randint(4,50),
               random.random()*1.5+0.4) for _ in range(28)],
}

# ── Logic ─────────────────────────────────────────────────────────────────────
def fmt2(n): return f"{int(n):02d}"

def set_dialog_pool(quotes):
    state["dialog_quotes"] = quotes
    state["dialog_idx"]    = random.randint(0, len(quotes)-1)
    state["dialog"]        = quotes[state["dialog_idx"]]
    state["dialog_timer"]  = pygame.time.get_ticks()

def get_time_str():
    r = max(0, int(state["remain"]))
    return f"{fmt2(r//3600)}:{fmt2((r%3600)//60)}:{fmt2(r%60)}"

def start_timer():
    total = state["input_h"]*3600 + state["input_m"]*60 + state["input_s"]
    if total <= 0:
        state["dialog"] = "* You must set a time first... genius."
        return
    state.update(total=total, remain=total, running=True,
                 paused=False, done=False, last_tick=time.time())
    set_dialog_pool(QUOTES_RUN)

def pause_timer():
    if not state["running"]: return
    state["paused"] = not state["paused"]
    if state["paused"]:
        state["dialog"] = "* SANS: taking a little nap, huh."
    else:
        state["last_tick"] = time.time()
        set_dialog_pool(QUOTES_RUN if state["remain"] > 60 else QUOTES_DANGER)

def cancel_timer():
    global screen
    state.update(running=False, paused=False, done=False,
                 remain=0, total=0,
                 shutdown_overlay=False, timesup_overlay=False)
    if screen.get_size() != (W, H):
        screen = pygame.display.set_mode((W, H))
    set_dialog_pool(QUOTES_IDLE)

def dismiss_timesup():
    state["timesup_overlay"] = False
    state["done"]            = False
    set_dialog_pool(QUOTES_IDLE)

def do_shutdown():
    os.system("shutdown /s /t 0")
    pygame.quit(); sys.exit()

def timer_done():
    state["running"] = False
    state["done"]    = True
    set_dialog_pool(QUOTES_DONE)
    force_foreground()
    if state["jumpscare_enabled"]:
        vp = get_video_path()
        if HAS_CV2 and vp:
            play_video_fullscreen(vp)
        force_foreground()
    if state["shutdown_enabled"]:
        state.update(shutdown_overlay=True, shutdown_cd=5, shutdown_last=time.time())
    else:
        state["timesup_overlay"] = True

# ── Video player ──────────────────────────────────────────────────────────────
def play_video_fullscreen(path):
    global screen
    cap = cv2.VideoCapture(path)
    if not cap.isOpened(): return

    fps         = cap.get(cv2.CAP_PROP_FPS) or 30
    frame_delay = 1.0 / fps

    wmp_proc = None
    try:
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 0
        uri = path.replace("\\", "/")
        ps  = (
            "Add-Type -AssemblyName PresentationCore;"
            "$p=New-Object System.Windows.Media.MediaPlayer;"
            f"$p.Open([System.Uri]::new('{uri}'));"
            "$p.Play();Start-Sleep 7200"
        )
        wmp_proc = subprocess.Popen(
            ["powershell", "-Command", ps],
            startupinfo=si,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    except Exception:
        pass

    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN | pygame.NOFRAME)
    sw, sh = screen.get_size()
    force_fullscreen_foreground()

    hf         = load_font(13)
    start_real = time.time()
    frame_num  = 0
    skipped    = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                cap.release()
                if wmp_proc: wmp_proc.terminate()
                unpin_topmost(); pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                skipped = True; break
        if skipped: break

        ret, frame = cap.read()
        if not ret: break

        fr  = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        fh, fw = fr.shape[:2]
        sc  = min(sw/fw, sh/fh)
        nw, nh = int(fw*sc), int(fh*sc)
        fr  = cv2.resize(fr, (nw, nh), interpolation=cv2.INTER_LINEAR)
        ox  = (sw-nw)//2; oy = (sh-nh)//2

        screen.fill(BLACK)
        screen.blit(pygame.surfarray.make_surface(fr.swapaxes(0,1)), (ox, oy))
        hint = hf.render("ESC = skip", False, (50,50,50))
        screen.blit(hint, (sw-hint.get_width()-14, sh-hint.get_height()-12))
        pygame.display.flip()
        clock.tick(fps)

        frame_num += 1
        wait = (start_real + frame_num*frame_delay) - time.time()
        if wait > 0: time.sleep(min(wait, 0.05))

    cap.release()
    if wmp_proc: wmp_proc.terminate()

    pre = pygame.Surface((W, H)); pre.fill(BLACK)
    screen = pygame.display.set_mode((W, H))
    unpin_topmost()
    screen.blit(pre, (0,0)); pygame.display.flip()
    force_foreground()

# ── Draw primitives ───────────────────────────────────────────────────────────
def px_text(surf, font, text, color, x, y, anchor="topleft"):
    s = font.render(text, False, color)
    r = s.get_rect(**{anchor: (x, y)})
    surf.blit(s, r); return r

def ut_box(surf, x, y, w, h, thick=3):
    pygame.draw.rect(surf, BLACK, (x, y, w, h))
    pygame.draw.rect(surf, WHITE, (x, y, w, h), thick)

def draw_heart(surf, cx, cy, size=10):
    r = max(2, size//2)
    pygame.draw.circle(surf, HEART, (cx-r//2, cy-r//4), r//2)
    pygame.draw.circle(surf, HEART, (cx+r//2, cy-r//4), r//2)
    pygame.draw.polygon(surf, HEART,
        [(cx-r, cy-r//4+1), (cx+r, cy-r//4+1), (cx, cy+r)])

def draw_stars(surf):
    t = pygame.time.get_ticks()/1000
    for (sx, sy, spd) in state["stars"]:
        a = int(160 + 90*math.sin(t*spd+sx))
        s = pygame.Surface((2,2), pygame.SRCALPHA)
        s.fill((255,255,255,a)); surf.blit(s, (sx, sy))

def wrap_lines(font, text, max_w):
    words = text.split(); lines = []; cur = ""
    for w in words:
        test = cur + (" " if cur else "") + w
        if font.size(test)[0] <= max_w: cur = test
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def draw_dialog(surf, text, x, y, w, h):
    ut_box(surf, x, y, w, h, 3)
    pad = 14; lh = 24
    lines = wrap_lines(F_MED, text, w - pad*2)
    for i, ln in enumerate(lines[:3]):
        px_text(surf, F_MED, ln, WHITE, x+pad, y+pad+i*lh)
    if state["blink"] and lines:
        lw = F_MED.size(lines[min(len(lines)-1, 2)])[0]
        bx = x + pad + lw + 4
        by = y + pad + min(len(lines)-1, 2)*lh + 4
        pygame.draw.rect(surf, WHITE, (bx, by, 7, 14))

def draw_hp_bar(surf, x, y, w, h, pct, danger=False):
    pygame.draw.rect(surf, BLACK, (x, y, w, h))
    pygame.draw.rect(surf, WHITE, (x, y, w, h), 2)
    iw = max(0, int((w-4)*pct))
    if iw > 0:
        col = (RED if state["danger_flash"] else DKRED) if danger else YELLOW
        pygame.draw.rect(surf, col, (x+2, y+2, iw, h-4))

def draw_input(surf, label, val, x, y, active):
    bc = YELLOW if active else WHITE
    bg = (18, 18, 0) if active else BLACK
    pygame.draw.rect(surf, bg, (x, y, 52, 30))
    pygame.draw.rect(surf, bc, (x, y, 52, 30), 2)
    if active:
        disp = state["input_buf"] if state["input_buf"] else f"{val:02d}"
        ts   = F_LG.render(disp, False, YELLOW)
        tr   = ts.get_rect(center=(x+26, y+15))
        surf.blit(ts, tr)
        if state["blink"]:
            pygame.draw.rect(surf, YELLOW, (tr.right+2, y+5, 2, 20))
    else:
        px_text(surf, F_LG, f"{val:02d}", WHITE, x+26, y+15, "center")
    px_text(surf, F_SM, label, GRAY, x+26, y-14, "center")

def draw_battle_btn(surf, icon, label, x, y, w, h, color, disabled=False):
    bc = tuple(int(c*0.3) for c in color) if disabled else color
    tc = tuple(int(c*0.35) for c in color) if disabled else color
    pygame.draw.rect(surf, BLACK, (x, y, w, h))
    pygame.draw.rect(surf, bc,    (x, y, w, h), 3)
    px_text(surf, F_BTN, f"{icon}{label}", tc, x+w//2, y+h//2, "center")

def draw_checkbox(surf, label, x, y, enabled, col_on, col_off):
    col = col_on if enabled else col_off
    bx, by, bs = x, y, 13
    pygame.draw.rect(surf, BLACK, (bx, by, bs, bs))
    pygame.draw.rect(surf, col,   (bx, by, bs, bs), 2)
    if enabled:
        pygame.draw.line(surf, col, (bx+2, by+6),  (bx+5, by+10), 2)
        pygame.draw.line(surf, col, (bx+5, by+10), (bx+11, by+3), 2)
    px_text(surf, F_SM, label, col, bx+bs+6, by+1)
    lw = F_SM.size(label)[0]
    return pygame.Rect(bx, by, bs+lw+10, bs+2)

def draw_shutdown_overlay(surf):
    ov = pygame.Surface((W, H), pygame.SRCALPHA)
    ov.fill((0,0,0,215)); surf.blit(ov, (0,0))
    cy = 50
    flash = state["danger_flash"]
    px_text(surf, F_XL, "GAME  OVER",
            RED if flash else DKRED, W//2, cy, "center"); cy += 56
    draw_dialog(surf, random.choice(QUOTES_DONE), 36, cy, W-72, 80); cy += 94
    cd    = max(0, int(state["shutdown_cd"]))
    cdcol = RED if cd <= 2 else ORANGE
    px_text(surf, F_LG, f"Shutting down in  {cd}...", cdcol, W//2, cy, "center"); cy += 44
    bw, bh = 250, 40
    bx = W//2 - bw//2
    ut_box(surf, bx, cy, bw, bh, 3)
    px_text(surf, F_BTN, "X  CANCEL SHUTDOWN", GREEN, W//2, cy+bh//2, "center")
    return pygame.Rect(bx, cy, bw, bh)

def draw_timesup_overlay(surf):
    ov = pygame.Surface((W, H), pygame.SRCALPHA)
    ov.fill((0,0,0,215)); surf.blit(ov, (0,0))
    now_ms = pygame.time.get_ticks()
    flash  = (now_ms//600)%2 == 0
    cy = 50
    px_text(surf, F_XL, "TIME'S  UP!",
            YELLOW if flash else ORANGE, W//2, cy, "center"); cy += 56
    draw_dialog(surf, "* SANS: welp. go to sleep, buddy.  * (PC is safe. Your dignity is not.)",
                36, cy, W-72, 80); cy += 94
    t    = now_ms/1000
    beat = 1.0 + 0.35*abs(math.sin(t*math.pi*1.5))
    draw_heart(surf, W//2, cy+14, int(20*beat)); cy += 38
    bw, bh = 230, 40
    bx = W//2 - bw//2
    ut_box(surf, bx, cy, bw, bh, 3)
    px_text(surf, F_BTN, "OK  (dismiss)", YELLOW, W//2, cy+bh//2, "center")
    return pygame.Rect(bx, cy, bw, bh)

# ── Layout constants — every y position calculated from the top ───────────────
PAD        = 22   # left/right margin
Y_TITLE    = 10
Y_TIMER    = 34
Y_HP       = 84   # HP bar row
Y_DIVIDER1 = 110
Y_SET      = 118  # "SET TIMER" label
Y_FIELDS   = 134  # H M S fields
Y_PRESETS  = 186  # preset buttons
Y_DIVIDER2 = 218
Y_OPT      = 226  # checkboxes
Y_DIVIDER3 = 260
Y_DIALOG   = 268  # dialog box
Y_BTNS     = 378  # battle buttons
Y_FOOTER   = 432

BTN             = {}
cancel_btn_rect = None
timesup_ok_rect = None

# ── Main loop ─────────────────────────────────────────────────────────────────
app_running = True
while app_running:
    now_ms = pygame.time.get_ticks()
    now_s  = time.time()
    clock.tick(60)

    # Countdown
    if state["running"] and not state["paused"] and not state["done"]:
        elapsed = now_s - state["last_tick"]
        if elapsed >= 1.0:
            ticks = int(elapsed)
            state["remain"]    = max(0, state["remain"] - ticks)
            state["last_tick"] = now_s - (elapsed - ticks)
            if state["remain"] == 60:
                set_dialog_pool(QUOTES_DANGER)
            if state["remain"] <= 0:
                timer_done()

    # Shutdown countdown
    if state["shutdown_overlay"]:
        state["shutdown_cd"] = max(0, 5 - (now_s - state["shutdown_last"]))
        if state["shutdown_cd"] <= 0:
            do_shutdown()

    # Animations
    if now_ms - state["blink_timer"] > 530:
        state["blink"] = not state["blink"]; state["blink_timer"] = now_ms
    if now_ms - state["danger_timer"] > 380:
        state["danger_flash"] = not state["danger_flash"]; state["danger_timer"] = now_ms
    if now_ms - state["dialog_timer"] > 3500 and not state["shutdown_overlay"] and not state["timesup_overlay"]:
        pool = state["dialog_quotes"]
        state["dialog_idx"] = (state["dialog_idx"]+1) % len(pool)
        state["dialog"]     = pool[state["dialog_idx"]]
        state["dialog_timer"] = now_ms

    # Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            app_running = False

        if event.type == pygame.KEYDOWN:
            af = state["active_field"]
            if af:
                if event.key == pygame.K_BACKSPACE:
                    state["input_buf"] = state["input_buf"][:-1]
                elif event.key in (pygame.K_RETURN, pygame.K_TAB):
                    v = int(state["input_buf"]) if state["input_buf"].isdigit() else state[f"input_{af}"]
                    if af=='h': state["input_h"] = min(23, v)
                    elif af=='m': state["input_m"] = min(59, v)
                    elif af=='s': state["input_s"] = min(59, v)
                    state["input_buf"] = ""; state["active_field"] = None
                elif event.unicode.isdigit() and len(state["input_buf"]) < 2:
                    state["input_buf"] += event.unicode
            else:
                if event.key == pygame.K_ESCAPE:
                    if state["timesup_overlay"]: dismiss_timesup()
                    else: cancel_timer()

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            if state["timesup_overlay"] and timesup_ok_rect:
                if timesup_ok_rect.collidepoint(mx, my): dismiss_timesup()
                continue
            if state["shutdown_overlay"] and cancel_btn_rect:
                if cancel_btn_rect.collidepoint(mx, my): cancel_timer()
                continue

            af = state["active_field"]
            if af:
                v = int(state["input_buf"]) if state["input_buf"].isdigit() else state[f"input_{af}"]
                if af=='h': state["input_h"] = min(23, v)
                elif af=='m': state["input_m"] = min(59, v)
                elif af=='s': state["input_s"] = min(59, v)
                state["input_buf"] = ""; state["active_field"] = None

            for name, rect in BTN.items():
                if rect.collidepoint(mx, my):
                    if   name == "start":
                        if state["running"] and state["paused"]: pause_timer()
                        elif not state["running"]: start_timer()
                    elif name == "pause":
                        if state["running"]: pause_timer()
                    elif name == "cancel":     cancel_timer()
                    elif name == "tog_sd":     state["shutdown_enabled"]  = not state["shutdown_enabled"]
                    elif name == "tog_js":     state["jumpscare_enabled"] = not state["jumpscare_enabled"]
                    elif name == "field_h":    state["active_field"]="h"; state["input_buf"]=""
                    elif name == "field_m":    state["active_field"]="m"; state["input_buf"]=""
                    elif name == "field_s":    state["active_field"]="s"; state["input_buf"]=""
                    elif name.startswith("preset_"):
                        mins = int(name.split("_")[1])
                        state["input_h"] = mins//60
                        state["input_m"] = mins%60
                        state["input_s"] = 0

    # ── DRAW ──────────────────────────────────────────────────────────────────
    screen.fill(BLACK)
    BTN.clear()

    draw_stars(screen)

    # Title
    px_text(screen, F_LG, "SHUTDOWN TIMER", WHITE, W//2, Y_TITLE, "center")

    # Big timer
    danger  = state["remain"] <= 60 and state["running"]
    t_col   = (RED if state["danger_flash"] else DKRED) if danger else YELLOW
    px_text(screen, F_XL, get_time_str(), t_col, W//2, Y_TIMER, "center")

    # HP bar row — fixed right edge at W-PAD
    hp_label_w = F_LG.size("TIMER  HP")[0]
    hp_lx      = PAD
    hp_bar_x   = hp_lx + hp_label_w + 10
    hp_bar_w   = W - PAD - hp_bar_x   # fills to right edge exactly
    pct        = (state["remain"]/state["total"]) if state["total"] > 0 else 1.0
    px_text(screen, F_LG, "TIMER  HP", WHITE, hp_lx, Y_HP)
    draw_hp_bar(screen, hp_bar_x, Y_HP+2, hp_bar_w, 18, pct, danger)

    # Divider
    pygame.draw.line(screen, DGRAY, (PAD, Y_DIVIDER1), (W-PAD, Y_DIVIDER1), 1)

    # SET TIMER label
    px_text(screen, F_SM, "SET TIMER", GRAY, W//2, Y_SET, "center")

    # H M S fields — evenly spaced, centred
    fld_w = 52; sep_w = 30; total_fld = fld_w*3 + sep_w*2
    fld_x0 = (W - total_fld)//2
    fh_x = fld_x0
    fm_x = fld_x0 + fld_w + sep_w
    fs_x = fld_x0 + (fld_w + sep_w)*2

    draw_input(screen, "H", state["input_h"], fh_x, Y_FIELDS, state["active_field"]=="h")
    draw_input(screen, "M", state["input_m"], fm_x, Y_FIELDS, state["active_field"]=="m")
    draw_input(screen, "S", state["input_s"], fs_x, Y_FIELDS, state["active_field"]=="s")
    BTN["field_h"] = pygame.Rect(fh_x, Y_FIELDS, fld_w, 30)
    BTN["field_m"] = pygame.Rect(fm_x, Y_FIELDS, fld_w, 30)
    BTN["field_s"] = pygame.Rect(fs_x, Y_FIELDS, fld_w, 30)

    # Colon separators
    cx1 = fh_x + fld_w + sep_w//2
    cx2 = fm_x + fld_w + sep_w//2
    px_text(screen, F_LG, ":", WHITE, cx1, Y_FIELDS+6, "center")
    px_text(screen, F_LG, ":", WHITE, cx2, Y_FIELDS+6, "center")

    # Preset buttons — 5 buttons evenly across PAD..W-PAD
    pb_count = 5
    pb_labels = [("5m",5),("15m",15),("30m",30),("1h",60),("2h",120)]
    pb_total_w = W - PAD*2
    pb_w = (pb_total_w - (pb_count-1)*6) // pb_count
    pb_x = PAD
    for label, mins in pb_labels:
        pygame.draw.rect(screen, BLACK,  (pb_x, Y_PRESETS, pb_w, 22))
        pygame.draw.rect(screen, ORANGE, (pb_x, Y_PRESETS, pb_w, 22), 2)
        px_text(screen, F_SM, label, ORANGE, pb_x+pb_w//2, Y_PRESETS+11, "center")
        BTN[f"preset_{mins}"] = pygame.Rect(pb_x, Y_PRESETS, pb_w, 22)
        pb_x += pb_w + 6

    # Divider
    pygame.draw.line(screen, DGRAY, (PAD, Y_DIVIDER2), (W-PAD, Y_DIVIDER2), 1)

    # Checkboxes — side by side
    r1 = draw_checkbox(screen, "Shutdown when done",
                       PAD, Y_OPT, state["shutdown_enabled"], GREEN, GRAY)
    BTN["tog_sd"] = r1
    r2 = draw_checkbox(screen, "Jumpscare video",
                       PAD + 200, Y_OPT, state["jumpscare_enabled"], PURPLE, GRAY)
    BTN["tog_js"] = r2

    # Divider
    pygame.draw.line(screen, DGRAY, (PAD, Y_DIVIDER3), (W-PAD, Y_DIVIDER3), 1)

    # Dialog box — fixed height, fits between divider and buttons
    draw_dialog(screen, state["dialog"], PAD, Y_DIALOG, W-PAD*2, 100)

    # Battle buttons — FIGHT / ACT / MERCY, fixed positions
    can_start  = not state["running"] or state["paused"]
    can_pause  = state["running"] and not state["paused"]
    can_cancel = state["running"] or state["paused"] or state["done"]

    btn_total = W - PAD*2
    btn_w = (btn_total - 12) // 3   # 2 gaps of 6px

    b1x = PAD
    b2x = PAD + btn_w + 6
    b3x = PAD + (btn_w+6)*2
    bh  = 42

    fight_lbl = "RESUME" if state["paused"] else "FIGHT"
    draw_battle_btn(screen, "\u2665 ", fight_lbl, b1x, Y_BTNS, btn_w, bh, YELLOW,  not can_start)
    draw_battle_btn(screen, "\u00bb ", "ACT",     b2x, Y_BTNS, btn_w, bh, ORANGE, not can_pause)
    draw_battle_btn(screen, "X ",      "MERCY",   b3x, Y_BTNS, btn_w, bh, ORANGE, not can_cancel)
    BTN["start"]  = pygame.Rect(b1x, Y_BTNS, btn_w, bh)
    BTN["pause"]  = pygame.Rect(b2x, Y_BTNS, btn_w, bh)
    BTN["cancel"] = pygame.Rect(b3x, Y_BTNS, btn_w, bh)

    # Footer — LV 1, status, warning
    if state["done"]:
        st, sc = "DONE",    RED
    elif state["paused"]:
        st, sc = "PAUSED",  ORANGE
    elif state["running"]:
        st, sc = "RUNNING", GREEN
    else:
        st, sc = "IDLE",    GRAY

    px_text(screen, F_SM, "LV  1",  WHITE, PAD,   Y_FOOTER+4)
    px_text(screen, F_SM, st,       sc,    W//2,   Y_FOOTER+4, "center")
    if state["running"] and not state["paused"]:
        warn     = "SHUTDOWN" if state["shutdown_enabled"] else "ALARM"
        warn_col = RED if state["shutdown_enabled"] else ORANGE
        px_text(screen, F_SM, f"! {warn} QUEUED", warn_col, W-PAD, Y_FOOTER+4, "topright")

    # Overlays
    cancel_btn_rect = None
    timesup_ok_rect = None
    if state["timesup_overlay"]:
        timesup_ok_rect = draw_timesup_overlay(screen)
    elif state["shutdown_overlay"]:
        cancel_btn_rect = draw_shutdown_overlay(screen)

    pygame.display.flip()

pygame.quit()
sys.exit()
