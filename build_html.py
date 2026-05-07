

import re
import os
import sys


CANDIDATES = ["index.html", "original_index.html",
              "src/index.html", "uploads/index.html"]


PERSIST_JS = r"""/* ================================================================
   PERSISTENCE LAYER + REAL AUTH (localStorage + backend API)
================================================================ */
const LS_KEY = 'hustler:state';
let _saveTimer = null;
let _restoring = false;

function persistableState() {
  return {
    currentPage:    state.currentPage,
    currentSection: state.currentSection,
    currentTab:     state.currentTab,
    activeFilter:   state.activeFilter,
    gigView:        state.gigView,
    userType:       state.userType,
    userName:       state.userName,
    userInitials:   state.userInitials,
    quizStep:       state.quizStep,
    quizAnswers:    state.quizAnswers,
    selectedRole:   state.selectedRole,
    availCells:     Array.from(state.availCells || []),
    activeEmployerFilter: state.activeEmployerFilter,
    platforms:      platforms,
    tutorials:      tutorials.map(t => ({ id:t.id, progress:t.progress, steps:t.steps })),
    completedQuiz:  state.completedQuiz === true,
  };
}
function saveStateLocal() {
  try { localStorage.setItem(LS_KEY, JSON.stringify(persistableState())); } catch(e){}
}
function saveStateRemote() {
  if (_saveTimer) clearTimeout(_saveTimer);
  _saveTimer = setTimeout(() => {
    fetch('/api/state', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify(persistableState()),
      credentials:'same-origin',
    }).catch(()=>{});
  }, 350);
}
function saveState() {
  if (_restoring) return;
  saveStateLocal();
  saveStateRemote();
}
function restoreState(data) {
  if (!data) return;
  _restoring = true;
  try {
    if (data.currentSection) state.currentSection = data.currentSection;
    if (data.currentTab)     state.currentTab     = data.currentTab;
    if (data.activeFilter)   state.activeFilter   = data.activeFilter;
    if (data.gigView)        state.gigView        = data.gigView;
    if (data.userType)       state.userType       = data.userType;
    if (data.userName)       state.userName       = data.userName;
    if (data.userInitials)   state.userInitials   = data.userInitials;
    if (typeof data.quizStep === 'number') state.quizStep = data.quizStep;
    if (Array.isArray(data.quizAnswers))   state.quizAnswers = data.quizAnswers;
    if (data.selectedRole !== undefined)   state.selectedRole = data.selectedRole;
    if (Array.isArray(data.availCells))    state.availCells = new Set(data.availCells);
    if (data.activeEmployerFilter)         state.activeEmployerFilter = data.activeEmployerFilter;
    state.completedQuiz = !!data.completedQuiz;
    if (Array.isArray(data.platforms)) {
      data.platforms.forEach((p,i) => {
        if (platforms[i]) {
          platforms[i].connected = !!p.connected;
          platforms[i].url       = p.url || '';
        }
      });
    }
    if (Array.isArray(data.tutorials)) {
      data.tutorials.forEach(saved => {
        const t = tutorials.find(x => x.id === saved.id);
        if (t) {
          if (typeof saved.progress === 'number') t.progress = saved.progress;
          if (Array.isArray(saved.steps)) {
            saved.steps.forEach((ss,i) => {
              if (t.steps[i]) {
                t.steps[i].done   = !!ss.done;
                t.steps[i].active = !!ss.active;
              }
            });
          }
        }
      });
    }
  } finally { _restoring = false; }
}

/* Auto-save on state changes */
const _origSwitchSection = switchSection;
switchSection = function(name){ _origSwitchSection(name); saveState(); };
const _origSwitchTab = switchTab;
switchTab = function(tabId){ _origSwitchTab(tabId); state.currentTab = tabId; saveState(); };
const _origSwitchLearnTab = switchLearnTab;
switchLearnTab = function(tabId){ _origSwitchLearnTab(tabId); state.currentTab = tabId; saveState(); };
const _origSwitchHustleTab = switchHustleTab;
switchHustleTab = function(tabId){ _origSwitchHustleTab(tabId); state.currentTab = tabId; saveState(); };
const _origSwitchTrustTab = switchTrustTab;
switchTrustTab = function(tabId){ _origSwitchTrustTab(tabId); state.currentTab = tabId; saveState(); };
const _origSelectRole = selectRole;
selectRole = function(id){ _origSelectRole(id); saveState(); };
const _origTogglePlatform = togglePlatform;
togglePlatform = function(idx){ _origTogglePlatform(idx); saveState(); };
const _origSelectQuizOption = selectQuizOption;
selectQuizOption = function(el, value, i){ _origSelectQuizOption(el, value, i); saveState(); };
const _origQuizNext = quizNext;
quizNext = function(){ _origQuizNext(); saveState(); };
const _origQuizBack = quizBack;
quizBack = function(){ _origQuizBack(); saveState(); };
const _origAvToggleCell = avToggleCell;
avToggleCell = function(key){ _origAvToggleCell(key); saveStateLocal(); };
const _origAvEndDrag = avEndDrag;
avEndDrag = function(){ _origAvEndDrag(); saveState(); };
const _origClearAvail = clearAvailability;
clearAvailability = function(){ _origClearAvail(); saveState(); };
const _origFilterGigs = filterGigs;
filterGigs = function(cat, el){ _origFilterGigs(cat, el); saveState(); };
const _origSwitchView = switchView;
switchView = function(v){ _origSwitchView(v); saveState(); };
const _origMarkStepDone = markStepDone;
markStepDone = function(tid, idx){ _origMarkStepDone(tid, idx); saveState(); };

function applyUserToUI(user) {
  if (!user) return;
  state.userName     = user.display  || user.username || 'chiz';
  state.userInitials = user.initials || (state.userName.slice(0,2).toUpperCase());
  const a1 = document.getElementById('nav-avatar');
  const a2 = document.getElementById('profile-avatar');
  const nm = document.getElementById('profile-name');
  if (a1) a1.textContent = state.userInitials;
  if (a2) a2.textContent = state.userInitials;
  if (nm) nm.textContent = state.userName;
}

const _origHandleLogin = handleLogin;
handleLogin = function(){
  const email = document.getElementById('login-email').value.trim();
  const pass  = document.getElementById('login-password').value;
  if (!email || !pass) { showToast('Please fill in all fields','error'); return; }
  showLoading();
  fetch('/api/login', {
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify({ email, password: pass }),
    credentials:'same-origin',
  }).then(r=>r.json().then(j=>({status:r.status, j}))).then(async ({status, j}) => {
    hideLoading();
    if (status === 200 && j && j.ok) {
      try {
        const r2 = await fetch('/api/me', { credentials:'same-origin' });
        const j2 = await r2.json();
        if (j2 && j2.state) restoreState(j2.state);
        if (j2 && j2.user)  applyUserToUI(j2.user);
      } catch(e){}
      initMainApp();
      if (j.user) applyUserToUI(j.user);
      if (state.currentSection) _origSwitchSection(state.currentSection);
      if (state.currentTab) try { _origSwitchTab(state.currentTab); } catch(e){}
      showPage('page-main');
      showToast('Welcome back, ' + (state.userName || 'friend') + '! :)','success');
    } else {
      const msg = (j && j.error === 'no_such_user')   ? 'No account with that email.' :
                  (j && j.error === 'wrong_password') ? 'Wrong password.' :
                  (j && j.error)                      ? j.error :
                  'Login failed.';
      showToast(msg, 'error');
    }
  }).catch(()=>{ hideLoading(); showToast('Network error','error'); });
};

const _origHandleSignup = handleSignup;
handleSignup = function(){
  const first = document.getElementById('reg-first').value.trim();
  const last  = document.getElementById('reg-last').value.trim();
  const email = document.getElementById('reg-email').value.trim();
  const pass  = document.getElementById('reg-password').value;
  const terms = document.getElementById('reg-terms').checked;
  if (!first || !last || !email || !pass) { showToast('Please fill in all required fields','error'); return; }
  if (!terms) { showToast('Please accept the terms','error'); return; }
  if (pass.length < 8) { showToast('Password must be at least 8 characters','error'); return; }
  showLoading();
  fetch('/api/signup', {
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify({ first, last, email, password: pass }),
    credentials:'same-origin',
  }).then(r=>r.json().then(j=>({status:r.status, j}))).then(({status, j}) => {
    hideLoading();
    if (status === 200 && j && j.ok) {
      if (j.user) applyUserToUI(j.user);
      showPage('page-quiz');
      initQuiz();
      showToast("Account created! Let's set up your pathway",'success');
    } else {
      const msg = (j && j.error === 'email_exists') ? 'An account with that email already exists.' :
                  (j && j.error)                    ? j.error : 'Signup failed.';
      showToast(msg, 'error');
    }
  }).catch(()=>{ hideLoading(); showToast('Network error','error'); });
};

const _origHandleLogout = handleLogout;
handleLogout = function(){
  showLoading();
  fetch('/api/logout', {method:'POST', credentials:'same-origin'})
    .then(()=>{
      hideLoading();
      try { localStorage.removeItem(LS_KEY); } catch(e){}
      showPage('page-login');
      const e1 = document.getElementById('login-email');
      const e2 = document.getElementById('login-password');
      if (e1) e1.value=''; if (e2) e2.value='';
      showToast('Logged out','info');
    });
};

const _origFinishQuiz = finishQuiz;
finishQuiz = function(){
  showLoading();
  fetch('/api/quiz', {
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify({ answers: state.quizAnswers }),
    credentials:'same-origin',
  }).then(r=>r.json()).then(j => {
    hideLoading();
    if (j && j.userType) state.userType = j.userType;
    state.completedQuiz = true;
    initMainApp();
    showPage('page-main');
    showToast('Pathway set!', 'success');
    saveState();
  }).catch(()=>{ hideLoading(); _origFinishQuiz(); });
};

document.addEventListener('DOMContentLoaded', async () => {
  adjustCalLayout();
  try {
    const r = await fetch('/api/me', { credentials:'same-origin' });
    const j = await r.json();
    if (j && j.authenticated) {
      if (j.state) restoreState(j.state);
      initMainApp();
      if (j.user) applyUserToUI(j.user);
      if (state.currentSection) _origSwitchSection(state.currentSection);
      if (state.currentTab) try { _origSwitchTab(state.currentTab); } catch(e){}
      showPage('page-main');
      return;
    }
  } catch(e){}
  showPage('page-login');
});
window.addEventListener('beforeunload', () => { saveStateLocal(); });
window.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') saveStateLocal();
});
</script>"""


def find_source():
    here = os.path.dirname(os.path.abspath(__file__))
    for rel in CANDIDATES:
        p = os.path.join(here, rel)
        if os.path.isfile(p):
            return p
    return None


def patch(html: str) -> str:
    s = html
    # 1) Account-owner only (Alex Rivera -> chiz). Diverse names sa ibang tao
    #    nanatili.
    s = s.replace("Alex Rivera",     "chiz")
    s = s.replace("alexrivera.dev",  "chiz.dev")
    s = s.replace("alex@hustler.io", "chiz@hustler.io")
    s = s.replace("alexrivera",      "chiz")
    s = s.replace("'AR'",            "'CH'")
    s = s.replace("Hi Alex!",        "Hi chiz!")
    s = s.replace("Alex delivered a stunning logo",
                  "chiz delivered a stunning logo")
    s = re.sub(r"\bAlex\b", "chiz", s)
    s = s.replace("userName: 'Alex Rivera'", "userName: 'chiz'")
    s = s.replace("userInitials: 'AR'",      "userInitials: 'CH'")
    s = s.replace('id="profile-name">Alex Rivera<', 'id="profile-name">chiz<')

    # 2) Replace the original DOMContentLoaded init block with the
    #    persistence + real-auth wiring.
    old_init = (
        "/* ================================================================\n"
        "   INIT\n"
        "================================================================ */\n"
        "document.addEventListener('DOMContentLoaded', () => {\n"
        "  showPage('page-login');\n"
        "  adjustCalLayout();\n"
        "});\n"
        "</script>"
    )
    if old_init not in s:
        raise SystemExit("Hindi makita ang INIT block. Ang index.html mo ba ay "
                         "yung original na inupload? Patingin ng /script tag "
                         "block — dapat may 'showPage(\\'page-login\\')' "
                         "sa loob ng DOMContentLoaded.")
    s = s.replace(old_init, PERSIST_JS)
    return s


def main():
    src = find_source()
    if not src:
        print("ERROR: Hindi mahanap ang original index.html sa folder na ito.")
        print("Ilagay ang original mong index.html sa parehong folder ng "
              "build_html.py, tapos patakbuhin ulit:")
        print("    python build_html.py")
        sys.exit(1)

    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(here, "templates")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "index.html")

    with open(src, "r", encoding="utf-8") as f:
        html = f.read()
    print(f"Read {len(html)} chars from {src}")
    new_html = patch(html)
    with open(out, "w", encoding="utf-8") as f:
        f.write(new_html)
    print(f"Wrote {len(new_html)} chars to {out}")
    print("\nTapos na! Patakbuhin na ang server: python app.py")


if __name__ == "__main__":
    main()
