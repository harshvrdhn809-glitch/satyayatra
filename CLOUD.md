# SatyaYatra — GitHub Actions par (laptop aur server ke bina)

Poora pipeline ek **public** GitHub repo mein chalta hai. Public isliye ki
public repo par GitHub Actions ke minute muft hain; private repo par mahine
ke 2,000 minute is kaam ke liye kam padte hain.

Public hone ka matlab: **code sabko dikhta hai, chaabiyan kisi ko nahi.**
Saari chaabiyan GitHub Secrets mein rehti hain. Run ke beech ka hisaab
(database, YouTube token, bani hui video) `STATE_KEY` se band hokar GitHub
ke cache mein jaata hai.

---

## Kaise chalta hai

`.github/workflows/satyayatra.yml` har 20 minute ek run chalata hai:

1. Nayi machine: ffmpeg, Devanagari font, Python package.
2. Pichhla hisaab cache se nikalta hai aur khulta hai (`cloud/state.sh unpack`).
3. `config.cloud.ini` → `config.ini`. Chaabiyan Secrets se environment ke
   raaste aati hain (`SY__<SECTION>__<KEY>`).
4. `sy_cloud.py` ~15 minute tak wahi kaam karta hai jo laptop par
   `sy_main.py` karta tha. Samay khatam hone ke baad naya kaam shuru nahi
   hota, par chalta hua render poora hota hai.
5. Hisaab dobara band hokar cache mein jaata hai. Ye tab bhi hota hai jab
   program beech mein gir jaye.

Laptop se farq:

- **Button tabhi chalta hai jab koi run chal rahi ho.** Run ke beech
  koi Telegram nahi sunta. GitHub `*/20` wali scheduled run aksar 3-5
  ghante mein ek hi chalata hai, isliye har run ~3 ghante (teen hisse x
  60 minute) chalti hai, aur us beech GitHub agli run katar mein rakhta
  hai. Run ke beech dabaya hua button khota nahi - Telegram use 24 ghante
  rakhta hai, agli run sabse pehle wahi padhti hai.
- **Laptop wala SatyaYatra band rakhiye.** Wo chalu ho to wahi bot ke
  button kheench leta hai (uske paas cloud ki video ka hisaab nahi, to wo
  chup-chaap chhod deta hai) - aur cloud ko kuch milta hi nahi.
- **`/naya` aur `/dobara` ki zaroorat nahi.** Har run taaza code se hi
  chalti hai. Repo mein badlav push kijiye, agli run use utha legi.
- **Samay India ka hai** (`TZ=Asia/Kolkata`), isliye bulletin ke ghante
  waise hi chalenge.

---

## Ek baar ka setup

### 1. Telegram bot — Camp Kelang wala NAHI

SatyaYatra ka bot **alag** hona chahiye. Program shuru hote hi bot ka
webhook hata deta hai. Wahi bot Camp Kelang ke Netlify listener par laga
ho to GBP ke Approve/Reject button kaam karna band kar denge.

### 2. YouTube — laptop wali do files

Laptop par YouTube do files se chalta hai. Dono ka poora text Secrets mein
jaata hai (Notepad mein kholiye, sab copy kijiye, Secret mein paste kijiye):

| laptop ki file (`C:\SatyaYatra\`) | Secret |
|---|---|
| `client_secret_....json` (Google Cloud se download ki hui) | `YOUTUBE_CLIENT_SECRET_JSON` |
| `youtube-token.json` | `YOUTUBE_TOKEN_JSON` |

Bas itna. Cloud ussi token se chalega, naya sign-in nahi chahiye.

**Har 7 din:** Google ki OAuth app abhi "Testing" mein hai, isliye token
har 7 din mein bekaar ho jaata hai (laptop par bhi yahi hota tha). Tab
Telegram par sandesh aayega. Laptop par `signin.bat` chalaiye, aur nayi
`youtube-token.json` ka text `YOUTUBE_TOKEN_JSON` Secret mein **dobara
daal dijiye**. Agli run naya token utha legi. Secret ka text badalte hi
wo purane token ki jagah lag jaata hai.

**Bina laptop ke (vaikalpik) - "TV" client:** Google Cloud Console →
APIs & Services → Credentials → Create Credentials → OAuth client ID →
**TVs and Limited Input devices**. Iska `client_id` aur `client_secret`
`YOUTUBE_DEVICE_CLIENT_ID` / `YOUTUBE_DEVICE_CLIENT_SECRET` Secrets mein
daaliye, aur Telegram par `/signin` likhiye. Program Telegram par ek code
bhejega, aap phone par daal denge. Uske baad har 7 din wala sign-in bhi
phone se hi hoga.

### 3. STATE_KEY banaiye

Ek lamba, random password. Masalan kisi bhi terminal mein:

```
openssl rand -base64 32
```

Ise kahin surakshit bhi likh lijiye. **Badal diya to purana hisaab nahi
khulega.** Tab run jaan-boojhkar ruk jaati hai, taaki khaali hisaab purane
hisaab ke upar na chadh jaye.

### 4. Secrets bhariye

Repo → Settings → Secrets and variables → Actions → New repository secret

| Secret | Zaroori? | Kya hai |
|---|---|---|
| `STATE_KEY` | **haan** | upar wala password |
| `GEMINI_API_KEY` | **haan*** | Gemini (aistudio.google.com -> Get API key). Script, art direction, tasveer-jaanch |
| `ANTHROPIC_API_KEY` | nahi | Claude - Gemini na chale to uski jagah (`[ai] fallback`) |
| `SARVAM_API_KEY` | **haan*** | aawaaz (Sarvam) |
| `ELEVENLABS_API_KEY` | * | aawaaz, agar `config.cloud.ini` mein `[tts] provider = elevenlabs` |
| `SATYAYATRA_TELEGRAM_BOT_TOKEN` | **haan** | SatyaYatra bot (alag bot!) |
| `SATYAYATRA_TELEGRAM_CHAT_ID` | **haan** | aapki chat ka number |
| `YOUTUBE_CLIENT_SECRET_JSON` | **haan** | laptop ki `client_secret_....json` ka text (kadam 2) |
| `YOUTUBE_TOKEN_JSON` | **haan** | laptop ki `youtube-token.json` ka text (kadam 2) |
| `YOUTUBE_DEVICE_CLIENT_ID`, `YOUTUBE_DEVICE_CLIENT_SECRET` | nahi | sirf phone se sign-in ke liye (kadam 2) |
| `CONTACT_EMAIL` | **haan** | Wikimedia ke liye pehchaan; iske bina Commons band |
| `PEXELS_API_KEY` | sujhaav | chalti footage |
| `PIXABAY_API_KEY` | nahi | ek aur stock source |
| `GCP_SA_JSON` | nahi | Veo/Vertex service account — poori JSON file ka text |
| `FB_PAGE_ID`, `FB_TOKEN`, `IG_USER_ID`, `GCS_BUCKET` | nahi | Facebook/Instagram (SOCIAL.md) |
| `HEYGEN_API_KEY` | nahi | HeyGen anchor - hont milte hue (neeche "HeyGen anchor") |
| `HEYGEN_AVATAR_ID` | nahi | sirf agar dashboard mein photo avatar banaya ho |
| `HEYGEN_LOOK_SERIOUS`, `HEYGEN_LOOK_NEUTRAL`, `HEYGEN_LOOK_POSITIVE` | nahi | Fatafat Reel - presenter ke teen look (neeche "Fatafat Khabar") |

\* Sarvam ya ElevenLabs, dono mein se ek. Gemini ki chaabi na ho to
`GCP_SA_JSON` wala service account bhi Gemini chala leta hai (Vertex AI,
Google Cloud ke billing se). Gemini app ki "Pro" subscription se API
chaabi nahi milti - wo alag hai.

Kaun sa AI chale: `config.cloud.ini` ka `[ai] provider` (`gemini` ya
`anthropic`).

Baaki settings (veo chalu ya nahi, kitni der mein kya chale) `config.cloud.ini`
mein hain. Wahan **kabhi chaabi mat likhiye** — wo file sabko dikhti hai.

### 5. Pehli jaanch

Actions → SatyaYatra → Run workflow → `mode = check`.
`sy_check.py` chalega: sab hara hona chahiye. YouTube sign-in par "dhyaan"
aana theek hai.

### 6. Laptop band, phir pehli run

**Cloud chalu karne se PEHLE laptop wala SatyaYatra band kijiye** (window
band, Task Scheduler se bhi hata dijiye). Dono ek saath chale to dono ek
hi Telegram bot se sandesh kheenchenge. Tab ek ka button doosre ko milega,
aur ek hi khabar do baar ban ya chadh sakti hai.

Phir Actions → SatyaYatra → Run workflow → `mode = run`. Ya agli 20 minute
wali run ka intezaar kar lijiye.

---

## Lambi video (8-10 minute) - `sy_long.py`

Ek din chhod kar ek lambi video: kisi BADE, CHALTE MAAMLE ki poori kahani -
maamla kya hai, kahan se shuru hua, vipaksh/aalochak kya keh rahe hain aur
sarkar/sanstha ka jawab kya hai, ab tak ka taaza update, aage kya. Settings
`config.cloud.ini` ke `[long]` mein.

**Mudda kaise chuna jaata hai:** trending SHABD nahi (wo ek din ka uchhaal
hota hai). Pichhle 3 din ke rashtriya akhbaaron ke shirshak padhe jaate hain,
Claude unme se wo maamle chhaantta hai jo kai din se, kai akhbaaron mein
chal rahe hain aur jinme vivad ya bada asar ho. Phir GDELT se pakka hota hai:
kam se kam 4 akhbaar aur 2 din. Google/YouTube/X sirf halka ishaara hain.
Sabse seedha: Telegram par **`/lambi <vishay>`** (jaise `/lambi chunav
aayog par vivad`) - bina vikalp ke seedha usi par video.

**Kaise chalti hai**

1. `start_hour` (7 baje) ke baad Telegram par 2-3 mudde aate hain, har ek ke
   saath ye ki wo kahan-kahan trend kar raha hai. Button dabaiye. 60 minute
   jawab na aaye to sabse upar wala khud chuna jaata hai. "Aaj lambi video
   nahi" dabane par kal phir poochha jaata hai.
2. 6-10 akhbaar ke lekh + Wikipedia ki prishthbhoomi se Claude apni script
   likhta hai (hook, poori kahani, timeline, kaun-kaun, dono paksh, aankde,
   asar, aage kya). Ek alag jaanch har vaakya ko srot se milati hai.
3. 40-60 drishya: pehle asli tasveer/footage. Jahan na mile wahan Veo ka
   prateekatmak 2D cartoon, screen par "AI चित्रण". Cartoon mein kalpanik
   kirdaar ho sakte hain, par kisi asli vyakti ki shakl kabhi nahi.
4. Render ke baad Telegram par **chhoti jhalak** (480p, 50 MB se kam - bot
   isse badi file nahi bhej sakta; poori na samaye to pehle 3 minute),
   thumbnail aur YouTube chapters. **✅ Publish** dabate hi POORI video
   (1080p) YouTube par unlisted jaati hai. 24 ghante jawab na aaye to
   video chhod di jaati hai (publish nahi).

Ye kaam **kai run mein** banta hai (mudda → script → drishya → cartoon →
render). Poore kaam mein aam taur par 2-5 ghante lagte hain - approval
wala sandesh usi din dopahar tak aa jaana chahiye. `/lambi` likh kar haal
dekhiye.

**Din ki ginti:** lambi video bhi `max_uploads_per_day` (4) mein ginti hai.

**Kharch (andaaza):** Veo cartoon sirf un tukdon par jinka asli drishya na
mile - aam taur par 10-25 clip, har clip 8 second. `veo-3.1-fast` par bina
aawaaz ~$0.10/second yaani ~$0.80 prati clip - ek lambi video par lagbhag
$8-20 (Google Cloud credit se). Pakka daam Google Cloud ki Vertex AI pricing
par dekhiye. Chhat: `veo_max_per_video` (40). Iske alawa Claude (script,
jaanch, shot list, tasveer-jaanch) aur aawaaz (~8,000 akshar) ka kharch.

**Band/chalu:** `/lambi off` / `/lambi on`. Sirf cartoon rokna ho to
`[long] veo = 0` (tab bina asli drishya wale tukdon par studio chalega).
Telegram ka `/veo off` lambi video ka cartoon bhi rokta hai. Turant ek
banwani ho to `/lambi abhi`; chalti hui rokni ho to `/lambi radd`.

**Koi naya Secret nahi chahiye.** Cartoon ke liye wahi `GCP_SA_JSON` jo
Veo ke liye hai. X ke trend `trends24.in` ke sarvajanik safhe se aate hain -
wo site badle ya ruke to bas X wala hissa chup-chaap chhoot jaata hai.
Facebook ka koi sarvajanik trend data nahi hai, isliye wo shaamil nahi.

**Samay:** workflow ka `timeout-minutes` 180 hai - lambi video ka render
(aawaaz + 10 minute render + end-card + jhalak, ~20-30 minute) ek hi run
mein hota hai. Kachcha saamaan (`work/lv_...`) render ke turant baad mit
jaata hai; upload/reject ke baad final video bhi.

---

## HeyGen anchor - hont milte hue (lip-sync)

Video mein channel ki wahi presenter (end-card wali) ab **khud bolti hui**
dikh sakti hai - hont hamari hi Sarvam wali aawaaz se milte hain. Aawaaz
nahi badalti; HeyGen sirf chehra/hont banata hai. Code: `sy_heygen.py`
(HeyGen), `sy_edit.py` (edit decision), `render_core.py` (khidkiyan).

**Kaun tay karta hai ki anchor kab dikhe:** har video ke liye, shot list
aur drishya dhoondhne ke BAAD (taaki pata ho kahan asli footage mila) aur
aawaaz banne ke baad (taaki har tukde ka asli samay pata ho). Har tukde par
teen mein se ek:

- **anchor** - anchor poori screen par (patti/ticker uske upar, jaise studio;
  us dauran neeche ke bole-shabd nahi)
- **pip** - footage poori screen, anchor daayein chhoti khidki mein
- **footage** - sirf footage

Claude newsroom editor ki tarah sujhaav deta hai, phir pakke niyam lagte
hain (Claude kuch bhi kahe): shuruaat aur ant anchor par; asli
footage/tasveer mili ho to footage; AI-chitran par PIP, studio/kuch nahi par
anchor; aankde/naam/bayan wale tukde par anchor poori screen par nahi;
anchor lagaataar 12 second se zyada poori screen par nahi; aur kul anchor
`[heygen] max_seconds_short` (30s) aur video ka 45% - jo kam ho. Lambi
video mein `max_seconds_long` (90s) aur 15%.

**Chalu karna (ek baar):**

1. app.heygen.com → Settings → API → naya key. Use Secret
   `HEYGEN_API_KEY` mein daaliye. (API ke credit plan ke credit se alag
   ho sakte hain - HeyGen ki billing dekhiye.)
2. Telegram par `/heygen on`. Haal: `/heygen`. Band: `/heygen off`.
3. Actions → Run workflow → `mode = check` - "HeyGen chaabi: chal rahi hai"
   aana chahiye (ye jaanch muft hai, koi video nahi banti).

**Chehra:** koi avatar banana zaroori nahi. Program end-card presenter
(`assets/endcard_presenter.mp4`) ka ek saaf frame EK baar HeyGen par chadhata
hai (asset id database mein yaad) aur har video mein wahi tasveer bolti hai
(HeyGen ka "image" video) - tasveer wahi, to chehra wahi. HeyGen ka asli
"photo avatar" API se ban to sakta hai, par HeyGen ke niyam ke mutaabik use
video mein lagaane se pehle **consent** (browser mein, recording ke saath)
chahiye - wo program khud nahi kar sakta. Agar aap chahein: HeyGen dashboard
→ Avatars → Create → Photo avatar, wahi tasveer daaliye, consent poora
kijiye, aur us avatar (look) ka id Secret `HEYGEN_AVATAR_ID` mein daaliye -
tab wahi avatar chalega.

**Kharch kaise ginein:** HeyGen minute ke hisaab se credit leta hai. Hum
POORI aawaaz nahi bhejte - sirf un tukdon ki jahan anchor dikhegi, ek hi
file mein jod kar (beech mein 0.4s chuppi). Isliye:

- ek chhoti video: ~10-30 second anchor (log mein: "HeyGen ko 14.0s ki
  aawaaz bheji")
- din ki pakki seema `[heygen] max_minutes_per_day` (3 minute) - iske baad
  us din anchor nahi, video purane raste se
- andaaza: `credit = (aaj ke second / 60) × HeyGen ka prati-minute rate`.
  Rate engine par nirbhar hai (default Avatar IV); HeyGen ke skill docs
  Avatar V ke liye ~6 credit/minute batate hain - apne plan ka pakka rate
  help.heygen.com ke "API pricing" par dekhiye. `/heygen` aaj ke second
  dikhata hai.
- Wahi aawaaz dobara bheji jaaye (run giri, video dobara bani) to naya
  video nahi banta - pichhla id database se.

**Kabhi nahi rukti:** switch band, chaabi nahi, seema poori, HeyGen fail ya
`wait_minutes` (20) mein video taiyaar nahi - to video bina HeyGen ke,
pehle jaisi (footage / studio, jaankari video mein Veo wala anchor). HeyGen
ki clip render ke turant baad mita di jaati hai (media cache na badhe).
Purani bolly/viral Reel par nahi - Fatafat Reel (neeche) par haan.

---

## Fatafat Khabar - 1 minute ki Reel (`sy_fatafat.py`)

**16 Oct 2026 se: har Reel mein EK viral khabar** (`[fatafat] mode = single`,
`sy_fatafat_story.py`). AI aaj ke shirshak + Google/YouTube/X trends se sabse
viral khabar ke 1-3 umeedwaar chunta hai; pehle umeedwaar ke 3 lekh tak
khol kar ~1 minute ka tathyon wala nichod - **4-6 hisse**, har hissa ek
tukda (Veo par 8 second), upar patti mein hisse ka naam:

`क्या हुआ` (hamesha pehla) > `पूरा मामला` > `असली बात` (hamesha) > `अहम तथ्य`
> `किसने क्या कहा` > `अब आगे`/`नतीजा` (hamesha aakhri) > subscribe.

Har hisse ka har ank srot mein milna chahiye - vaikalpik hisse mein na mile
to wo hissa hat-ta hai, zaroori hisse mein na mile to wo khabar chhod kar
agla umeedwaar. Reel lambi ho to sirf vaikalpik hisse hat-te hain. Ek hissa
Veo se na bane to koi hissa nahi hat-ta (kahani toot-ti) - poori Reel ek hi
Sarvam aawaaz mein. Jis hisse ki apni tasveer na mile wo paas wale hisse
ki leta hai. Hisson ki ginti: `story_parts_min` / `story_parts_max` (4/6).
Purana roop (ek Reel mein 3-5 khabrein): `mode = multi` - neeche ka varnan
usi ka hai, baaki sab (anchor, chehra, aawaaz, baari, approval) dono par ek.

Purana roop: din ki sabse badi/trending **3-5 khabrein, 60 second se kam**, 9:16 mein.
Reel **seedhe pehli khabar se** shuru hoti hai (9 Oct 2026 - shuru ki "आज
की चार बड़ी ख़बरें, फटाफट" wali clip hata di; wapas chahiye to `[fatafat]
hook = 1`), har khabar ~8-12 second, ant mein subscribe. **Anchor hi mukhya hai** (HeyGen, wahi
end-card wali presenter) - khabar ki tasveer/clip upar chhoti khidki mein,
har khabar par bada headline card, "ख़बर 2/4" aur progress ki dhaariyaan,
aur bade Devanagari captions (log bina aawaaz dekhte hain). Settings
`config.cloud.ini` ke `[fatafat]` mein. Code: `sy_fatafat.py` (khabar,
script, tone, kram), `sy_fatafat_render.py` (9:16 render).

**Kab:** `[fatafat] hours = 8, 13, 18` - subah 8, dopahar 1 aur shaam 6
ke baad ek-ek (din mein 3 Reel).
Din ki `max_uploads_per_day` (4) mein ginti hai. Aaj ki jo Reel abhi
banni baaki hain, **unki jagah aarakshit rehti hai** - aam khabar/jaankari
video us jagah ko nahi le sakti (8 Oct 2026: shaam ki Reel isi wajah se
chhooti thi). Isliye 3 Reel/din par aam video din mein lagbhag 1 hi. Telegram: `/fatafat` (haal), `/fatafat on|off`,
`/fatafat abhi` (turant ek). Approval wahi ✅/❌ (Telegram par 540x960 ki
chhoti jhalak); ✅ ke baad YouTube Shorts (#Shorts), phir Facebook Page aur
Instagram Reels (`/social on` + SOCIAL.md).

**Purani bolly/viral Reel band** (`[schedule] reels_per_day = 0`) - din
ki 4 mein dono nahi samaati; "Reel jyada" ab Fatafat ki 3 baari se. Wapas
chahiye to 3 kar dijiye (aur `[fatafat] hours` kam).

**Khabrein kaise chuni jaati hain:** pichhle ~18 ghante ke rashtriya
akhbaaron ke shirshak (wahi feeds jo lambi video ke mudde ke liye) +
Google/YouTube/X trends -> Claude 3-5 alag, bade asar wali khabrein chunta
hai (pichhli Reel wali dobara nahi) -> har khabar ke 1-2 lekh khol kar
Claude chhote vaakyon mein likhta hai, **tathya sirf srot se**. Pakki
jaanch: script ka koi bhi ank srot mein na mile to wo khabar chhod di
jaati hai.

**Prasiddh vyakti ki khabar par unka hi drishya** (8 Oct 2026). Claude har
khabar ke kendra ke jaane-maane vyakti ka naam (`people_en`, srot se mel
khata hua) deta hai. Phir kram: Commons par us vyakti ki apni category ka
**video** (chalti footage) -> Wikipedia lekh ki mukhya **tasveer** ->
Commons category ki tasveer -> tab jaakar jagah/sanstha ki khoj. Sirf muft
licence wale srot - news channel / YouTube ki footage nahi (copyright
strike). Bahut se logon ka Commons par video hota hi nahi - tab unki asli
tasveer (chehra upar rakh kar, halki chaal ke saath) aati hai.

**Stock footage ke liye do muft chaabiyan zaroor daaliye:** `PEXELS_API_KEY`
(pexels.com/api) aur `PIXABAY_API_KEY` (pixabay.com/api/docs). Ye khaali
hon to jagah/cheez ki chalti footage ka bada srot band rehta hai aur zyada
tukdon par Veo/studio aata hai.

**Anchor ab Google Veo se (Oct 2026, default) - `[fatafat] anchor = veo`.**
HeyGen ka API mehenga laga, isliye Reel ka anchor ab Google ke Veo (wahi
model jo Gemini app mein video banata hai) se banta hai - Vertex AI ke
raaste, wahi `GCP_SA_JSON` jo Veo drishya ke liye hai. Har tukda (hook, har
khabar, CTA) Veo ka ek 8 second ka clip hai jismein presenter us line ko
**khud Hindi mein bolti hai** - aawaaz Veo ki (Sarvam ki nahi), hont apne aap
milte hain. Isliye Veo wali Reel mein har khabar ki line chhoti (~100
akshar, 10-15 shabd) - Claude ko yahi niyam jaata hai. Lambi line wala
tukda Sarvam aawaaz mein bina anchor.

- **Ek Reel, ek chehra:** pehla clip end-card presenter ki tasveer se; Veo
  wo tasveer roke to pehla clip sirf prompt se, aur baaki sab usi pehle
  clip ke frame se. Wo bhi ruke to baaki tukde bina anchor - doosra chehra
  kabhi nahi.
- **Tone:** gambhir khabar par "serious, no smile", achhi par "slight
  smile", baaki neutral - har clip ke prompt mein.
- **Gemini app ka Pro subscription kyun nahi:** wo sirf app/website mein
  haath se chalta hai - program use nahi chala sakta (koi API nahi; API ka
  bill alag hota hai, aur app ko robot se chalana Google ke niyamon ke
  khilaaf). Haath se banaye clip chahein to `assets/` mein daal sakte hain,
  par roz ki Reel apne aap Vertex AI se hi banegi.
- **Chuppi nahi rehti (8 Oct 2026):** Veo clip ko poore 8 second tak
  kheenchta hai, isliye bolne se pehle, beech mein aur ant mein chuppi reh
  jaati thi. Ab do pehre hain: prompt mein saaf mana ("pehle frame se bolo,
  beech mein mat ruko, apni taraf se kuch mat kaho"), aur uske BAAD naap kar
  kaat-chhant - aage-peeche ki poori chuppi, aur beech ki har wo chuppi jo
  0.34 second se lambi ho (uski jagah 0.16 second ki saans bachti hai).
  Video aur aawaaz dono ek saath kat-te hain, isliye hont milte rehte hain.
  Sarvam wali aawaaz (jahan Veo na lage) ke kinaare ki chuppi bhi kat-ti
  hai, aur do khabron ke beech ka gap 0.30 se 0.18 second.
- **Naya chehra har Reel par** (`[fatafat] veo_faces = rotate`, default):
  paanch kalpanik presenter (`sy_fatafat_veo.FACES` - stree aur purush
  dono) baari-baari, pichhli Reel wala chehra dobara nahi. **Ek Reel mein
  ek hi chehra** rehta hai (purana usool). Hamesha wahi end-card wali
  presenter chahiye to `veo_faces = fixed`.
- **Ek Reel, ek aawaaz (12 Oct 2026):** Veo har clip ki aawaaz naye sire
  se banata hai, isliye har khabar par aawaaz badal jaati thi. Ab teen
  pehre: (1) har chehre ki ek pakki aawaaz ka vivran har clip ke prompt mein
  ("wahi pitch, wahi lehja"); (2) render se pehle har tukde ka pitch naap
  kar sab ek pitch par (raftaar wahi - hont milte rehte hain; zyada se
  zyada 3 semitone) aur volume ek barabar (`sy_fatafat_voice.py`); (3) Veo
  aur Sarvam ki aawaaz kabhi ek Reel mein nahi - jo tukda Veo se na bane wo
  hat jaata hai, ya itni khabrein na bachen to poori Reel Sarvam aawaaz mein.
  Fail hua Veo clip ek baar dobara banta hai.
- **Dhyan:** Veo kabhi-kabhi line ka koi shabd badal/chhod sakta hai -
  captions hamari likhi line ke hain. Telegram jhalak mein ank aur naam
  sunkar hi ✅ dabaiye.
- **Kharch (andaaza, pakka rate Google Cloud ki Vertex AI pricing par
  dekhiye):** Veo 3.1 Fast aawaaz ke saath ~$0.10-0.12 prati second (720p/
  1080p) - har clip poore 8 second ka, yaani ~$0.8-1.0 (~₹70-85). Ek Reel
  mein 5-7 clip = ~₹400-600; din mein 3 Reel = ~₹1,200-1,800 - ye Google
  Cloud credit se katta hai (Veo drishya bhi usi credit se). Seema:
  `veo_max_clips_per_day` (21); kam karni ho to 14 (2 Reel) ya
  `veo_resolution = 720p`. Telegram par `/fatafat` aaj ke clip dikhata hai.
- Wapas HeyGen: `/fatafat anchor heygen`; bina anchor: `/fatafat anchor none`.

**Anchor ka chehra khabar ke hisaab se (HeyGen raasta).** Har khabar ka tone alag Claude
call tay karti hai: `serious` (maut, haadsa, apraadh, aapda), `neutral`,
`positive` (achhi khabar). Upar se pakka niyam: maut/haadsa/hatya/baadh
jaise shabd hon to hamesha serious, Claude kuch bhi kahe. Har khabar
HeyGen ka ALAG video hai, isliye har ek ka chehra alag ho sakta hai:

1. **Looks (sabse bharosemand - aapko ek baar banana hai).** HeyGen
   dashboard -> Avatars -> wahi presenter (photo avatar) -> naya look /
   "Generate look". Teen look banaiye, prompt jaise:
   - gambhir: *"same woman, serious and sombre expression, no smile, news studio"*
   - neutral: *"same woman, calm neutral professional expression, news studio"*
   - muskaan: *"same woman, slight warm smile, news studio"*
   Har look ka id (look ke ⋯ menu / API `GET /v3/avatars/looks` mein `id`)
   Secrets `HEYGEN_LOOK_SERIOUS`, `HEYGEN_LOOK_NEUTRAL`,
   `HEYGEN_LOOK_POSITIVE` mein. Photo avatar par HeyGen ka consent pehle
   poora hona chahiye (upar "Chehra").
2. **Har tone ka motion nirdesh** (`motion_prompt` + `expressiveness`,
   Avatar IV) - hamesha lagta hai. Look na hon to sirf yahi: wahi ek tasveer,
   gambhir khabar par "serious, no smile" ka nirdesh. **Imaandari se:**
   HeyGen ise mukhya roop se harkat (sir/haath) ke liye batata hai - chehre
   ka bhaav tasveer se hi aata hai. Agar end-card wali tasveer mein
   presenter muskura rahi hai to bina looks ke gambhir khabar par bhi
   halki muskaan reh sakti hai. Isliye looks zaroor banaiye.
3. **Aawaaz ka tone nahi badla** - Sarvam (bulbul) mein bhaav ka koi
   switch nahi, aur pace badalne se aawaaz robotic hui thi (sy_tts.py).
   Aawaaz har khabar par ek jaisi saaf news-aawaaz hai.

`/fatafat` aur `/heygen` dikhate hain ki looks lage hain ya nahi.

**HeyGen ka API credit khatam ho** (HTTP 402 / "insufficient credit"): 6
ghante HeyGen ki koshish band, Telegram par din mein ek sandesh, `/heygen`
mein "API credit KHATAM". app.heygen.com par **API credit** bhariye (plan ke
credit se alag), phir `/heygen on` - rok turant hat-ti hai.

**Kabhi nahi rukti:** HeyGen band (`/heygen off`), chaabi nahi, aaj ka kota
kam (poori Reel ka anchor ek saath - aadha nahi), ya koi tukda fail/der -
to wo tukda bina anchor ke: khabar ki tasveer poori screen par, headline
card aur captions waise hi. Sirf anchor band karna ho (HeyGen chalu rakh
kar): `[fatafat] heygen = 0`.

**Kharch (andaaza):** ek Reel ~50-58 second ka anchor (5-7 chhote HeyGen
video). Din mein 3 = ~2.5-3 minute - `[heygen] max_minutes_per_day` (3)
lagbhag poora; baaki video mein anchor tab nahi lagega, aur pehle wali video
ne kota kha liya to shaam ki Reel bina anchor bhi ban sakti hai. Teeno par
pakka anchor chahiye to `max_minutes_per_day` 4-5 kijiye (kharch badhega). Credit = minute × aapke plan ka
HeyGen rate (Avatar IV; pakka rate help.heygen.com "API pricing"). Iske
alawa Claude (chunav + script + tone, ~3 call) aur Sarvam (~700 akshar)
prati Reel. Veo ka koi kharch nahi.

## Dhyan dene layak

- **Cache ki seema 10 GB hai, aur 7 din bina chhue cache mit jaata hai.**
  Har run chhooti hai, isliye aam taur par koi dikkat nahi. Par Actions
  hafte bhar band rahe to hisaab mit jayega aur nayi shuruaat hogi.
  Tab YouTube sign-in dobara hoga, aur purani khabrein dobara aa sakti hain.
- **Bani hui video 2 din rakhi jaati hai** (`keep_output_days`). Jo video
  approval ya upload ka intezaar kar rahi hai, wo run ke beech cache mein
  rehti hai.
- **Laptop ka purana hisaab:** laptop wala program band karke
  `C:\SatyaYatra\satyayatra.db` file Telegram par bot ko (file ke roop
  mein) bhej dijiye. Agli run use padh kar jod leti hai - laptop par ban
  chuke vishay aur khabrein phir dobara nahi banti. Dobara bhejne se kuch
  nahi bigadta.
- **Kuch sites GitHub ke server ko rok sakti hain.** Google Trends ya kuch
  news sites datacentre wali requests par 429 ya block de sakti hain. Aisa
  hua to log mein "nahi khula" dikhega, aur program doosre srot se kaam
  chalata hai.
- **GitHub ke niyam.** Actions mukhya roop se code build aur test karne ke
  liye hai. Har 20 minute wala aisa kaam aam hai, par GitHub ise kabhi
  zyada maan sakta hai. Rok lagi to `SERVER.md` wala VPS tareeka tayyar hai.
- **Band karna:** Actions → SatyaYatra → `...` → Disable workflow.
