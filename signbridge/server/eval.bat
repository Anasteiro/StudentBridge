@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
rem Phase 2 evaluation. Reads videos and your sign library; never changes them. Results: eval_runs\
set "EV=server\.venv-eval\Scripts\python.exe"
if not exist "%EV%" (
  echo  First time: making a separate Python environment for the evaluation tools ^(a few minutes^)...
  python -m venv server\.venv-eval || (echo Python not found. & pause & exit /b 1)
  "%EV%" -m pip install --upgrade pip >nul
  "%EV%" -m pip install -r tools\eval\requirements.txt || (echo Installing failed - send me the text above. & pause & exit /b 1)
)
:menu
echo.
echo  ====================================================
echo   SignBridge - evaluation (Phase 2). Changes nothing in the app.
echo  ====================================================
echo   1 = inventory of a video folder (e.g. Spread the Sign) - reads only
echo   2 = make the evaluation subset from an inventory
echo   3 = tracking baseline in Chrome: MediaPipe only
echo   4 = tracking baseline in Chrome: with RTMW-x and WiLoR
echo   5 = avatar (retargeting) baseline on your library
echo   6 = compare two runs
echo   7 = stability test: the subset mirrored, tracked again (MediaPipe only)
echo   8 = stability test with RTMW-x and WiLoR
echo   9 = closed loop: avatar rendered and tracked again, both trackers
echo   F = FINAL TEST on never-used CERTH videos (subset v2 holdout): both trackers, old vs new arms
echo   M = Phase 3: arm scale test on the closed loop (Python only, ~2 min; run L first)
echo   L = Phase 3: new 3D arms on your EXISTING runs (Python only, ~5 min, no tracking)
echo   R = research ideas: RTMW3D depth + handshape priors, bigger closed loop (60 signs; ~1-2 h; NOT while F runs)
echo   T = Phase 6: live delay test - start.bat must be running; plays a lecture recording into it (~5 min)
echo   0 = exit
set "C="
set /p "C=  Choose: "
if "%C%"=="1" goto inv
if "%C%"=="2" goto sub
if "%C%"=="3" goto tr
if "%C%"=="4" goto trx
if "%C%"=="5" goto rig
if "%C%"=="6" goto cmp
if "%C%"=="7" goto stab
if "%C%"=="8" goto stabx
if "%C%"=="9" goto loop
if /i "%C%"=="L" goto lift
if /i "%C%"=="M" goto liftm
if /i "%C%"=="F" goto final
if /i "%C%"=="R" goto research
if /i "%C%"=="T" goto latency
exit /b 0
:inv
set "F=C:\Users\aanas\PycharmProjects\WelcomeScreen\spreadthesign_greek_all"
set /p "F=  Folder [%F%]: "
set "N=sts"
set /p "N=  Short name for this inventory [%N%]: "
set "S=unknown"
set /p "S=  Where did these videos come from? [%S%]: "
set "L="
set /p "L=  Label list file for CERTH (e.g. C:\...\train_greek_iso.csv), or Enter to search near the folder: "
if defined L (
  "%EV%" tools\eval\inventory.py "%F%" --out eval_runs\inventory_%N% --source "%S%" --labels "%L%"
) else (
  "%EV%" tools\eval\inventory.py "%F%" --out eval_runs\inventory_%N% --source "%S%"
)
echo  Send me eval_runs\inventory_%N%\summary.json
goto menu
:sub
set "N=certh"
set /p "N=  Inventory name [%N%]: "
set "V=v2"
set /p "V=  Subset version [%V%] (v1 already used - do not overwrite it): "
"%EV%" tools\eval\subset.py eval_runs\inventory_%N% --n 160 --out eval_runs\subset_%N%_%V%.json
goto menu
:tr
set "N=certh"
set /p "N=  Subset name [%N%]: "
"%EV%" tools\eval\run.py track --subset eval_runs\subset_%N%_v1.json --split dev --run baseline_%N%_mp --browser chrome
echo  Send me eval_runs\baseline_%N%_mp\metrics\summary.json and manifest.json
goto menu
:trx
set "N=certh"
set /p "N=  Subset name [%N%]: "
"%EV%" tools\eval\run.py track --subset eval_runs\subset_%N%_v1.json --split dev --run baseline_%N%_rtmw_wilor --rtmw --wilor --browser chrome
echo  Send me eval_runs\baseline_%N%_rtmw_wilor\metrics\summary.json and manifest.json
goto menu
:rig
"%EV%" tools\eval\run.py rig --library server\signs --per-kind 60 --run baseline_rig_pc --browser chrome
echo  Send me eval_runs\baseline_rig_pc\metrics\summary.json
goto menu
:stab
set "N=certh_v1"
set /p "N=  Subset file name without subset_ and .json [%N%]: "
"%EV%" tools\eval\variants.py eval_runs\subset_%N%.json --kind flip
"%EV%" tools\eval\run.py track --subset eval_runs\subset_%N%_flip.json --split dev --run stab_%N%_mp_flip --browser chrome
echo  Comparing with the original run...
"%EV%" tools\eval\stability.py baseline_certh_mp stab_%N%_mp_flip --flip
goto menu
:stabx
set "N=certh_v1"
set /p "N=  Subset file name without subset_ and .json [%N%]: "
"%EV%" tools\eval\variants.py eval_runs\subset_%N%.json --kind flip
"%EV%" tools\eval\run.py track --subset eval_runs\subset_%N%_flip.json --split dev --run stab_%N%_rtmw_wilor_flip --rtmw --wilor --browser chrome
"%EV%" tools\eval\stability.py baseline_certh_rtmw_wilor stab_%N%_rtmw_wilor_flip --flip
echo  Send me eval_runs\stab_%N%_rtmw_wilor_flip\stability.json
goto menu
:loop
echo  1/5 rendering 16 library signs on the avatar...
"%EV%" tools\eval\run.py render --library server\signs --per-kind 8 --size 640x480 --run loop_pc --browser chrome
echo  2/5 turning the pictures into videos...
"%EV%" tools\eval\loop.py videos loop_pc
echo  3/5 tracking them with MediaPipe...
"%EV%" tools\eval\run.py track --subset eval_runs\subset_loop_pc_videos.json --run loop_pc_mp --browser chrome
"%EV%" tools\eval\loop.py combine loop_pc loop_pc_mp
echo  4/5 tracking them with RTMW-x and WiLoR...
"%EV%" tools\eval\run.py track --subset eval_runs\subset_loop_pc_videos.json --run loop_pc_rtmw_wilor --rtmw --wilor --browser chrome
"%EV%" tools\eval\loop.py combine loop_pc loop_pc_rtmw_wilor
echo  5/5 done. Send me eval_runs\loop_pc_mp_loop\metrics\summary.json and eval_runs\loop_pc_rtmw_wilor_loop\metrics\summary.json
goto menu
:lift
rem Phase 3: re-derive arm targets from the keypoints your runs already saved. Writes new *_lift* folders; the
rem original runs are not changed. Then measures accuracy (closed loop) and consistency (mirror test).
set "O=eval_runs\phase3_send"
if not exist "%O%" mkdir "%O%"
set "LA=--no-yaw --depth-smooth 2"
echo  1/3 closed loop: re-joining tracked videos with the truth (keeps the keypoints this time)...
"%EV%" tools\eval\loop.py combine loop_pc loop_pc_mp
"%EV%" tools\eval\loop.py combine loop_pc loop_pc_rtmw_wilor
for %%R in (loop_pc_mp_loop loop_pc_rtmw_wilor_loop) do (
  "%EV%" tools\eval\relift.py %%R --profile run %LA%
  copy /y "eval_runs\%%R\metrics\summary.json" "%O%\%%R_old.json" >nul
  copy /y "eval_runs\%%R_lift_noyaw_run_ds2\metrics\summary.json" "%O%\%%R_lift.json" >nul
  copy /y "eval_runs\%%R_lift_noyaw_run_ds2\lift_info.json" "%O%\%%R_lift_info.json" >nul
)
echo  2/3 CERTH runs and their mirrored copies...
for %%R in (baseline_certh_mp baseline_certh_rtmw_wilor stab_certh_v1_mp_flip stab_certh_v1_rtmw_wilor_flip) do (
  "%EV%" tools\eval\relift.py %%R --profile signer %LA%
  copy /y "eval_runs\%%R_lift_noyaw_signer_ds2\profiles.json" "%O%\%%R_profiles.json" >nul
)
echo  3/3 mirror test, old arms vs new arms...
"%EV%" tools\eval\stability.py baseline_certh_mp stab_certh_v1_mp_flip --flip > "%O%\stab_mp_old.json"
"%EV%" tools\eval\stability.py baseline_certh_mp_lift_noyaw_signer_ds2 stab_certh_v1_mp_flip_lift_noyaw_signer_ds2 --flip > "%O%\stab_mp_lift.json"
"%EV%" tools\eval\stability.py baseline_certh_rtmw_wilor stab_certh_v1_rtmw_wilor_flip --flip > "%O%\stab_rtmw_old.json"
"%EV%" tools\eval\stability.py baseline_certh_rtmw_wilor_lift_noyaw_signer_ds2 stab_certh_v1_rtmw_wilor_flip_lift_noyaw_signer_ds2 --flip > "%O%\stab_rtmw_lift.json"
echo.
echo  Done. Send me ALL the files in %O%
explorer "%O%"
goto menu
:liftm
set "O=eval_runs\phase3_send2"
if not exist "%O%" mkdir "%O%"
for %%R in (loop_pc_mp_loop loop_pc_rtmw_wilor_loop) do (
  "%EV%" tools\eval\relift.py %%R --profile run --no-yaw --depth-smooth 2 --scale frame
  copy /y "eval_runs\%%R_lift_noyaw_run_ds2_fs\metrics\summary.json" "%O%\%%R_lift_frame.json" >nul
  "%EV%" tools\eval\relift.py %%R --profile run --no-yaw --depth-smooth 0
  copy /y "eval_runs\%%R_lift_noyaw_run\metrics\summary.json" "%O%\%%R_lift_nosmooth.json" >nul
)
echo.
echo  Done. Send me ALL the files in %O%
explorer "%O%"
goto menu
:final
rem Phase 3 final test. Holdout videos never used for tuning (subset v1 excluded). Reads videos; writes eval_runs only.
set "O=eval_runs\final_send"
if not exist "%O%" mkdir "%O%"
set "CF="
set /p "CF=  CERTH videos folder (the one you used for option 1 before): "
set "CL="
set /p "CL=  CERTH label list file (e.g. ...\train_greek_iso.csv), or Enter to search near the folder: "
echo  1/7 inventory with real labels (resumes if interrupted)...
if defined CL (
  "%EV%" tools\eval\inventory.py "%CF%" --out eval_runs\inventory_certh2 --source "CERTH GSL" --labels "%CL%"
) else (
  "%EV%" tools\eval\inventory.py "%CF%" --out eval_runs\inventory_certh2 --source "CERTH GSL"
)
if not exist eval_runs\inventory_certh2\summary.json (echo  STOPPED: the inventory failed - send me the text above. & pause & goto menu)
copy /y eval_runs\inventory_certh2\summary.json "%O%\inventory_summary.json" >nul
echo  2/7 subset v2 (videos of subset v1 excluded)...
if exist eval_runs\subset_certh_v1.json (
  "%EV%" tools\eval\subset.py eval_runs\inventory_certh2 --n 200 --out eval_runs\subset_certh_v2.json --exclude eval_runs\subset_certh_v1.json
) else (
  "%EV%" tools\eval\subset.py eval_runs\inventory_certh2 --n 200 --out eval_runs\subset_certh_v2.json
)
findstr /c:"\"holdout\"" eval_runs\subset_certh_v2.json >nul || (echo  STOPPED: subset v2 has no holdout videos - send me the text above. & pause & goto menu)
rem mirrored copies of the HOLDOUT videos (variants.py makes dev copies unless told otherwise)
"%EV%" tools\eval\variants.py eval_runs\subset_certh_v2.json --kind flip --split holdout
copy /y eval_runs\subset_certh_v2.json "%O%\subset_v2.json" >nul
echo  3/7 tracking the HOLDOUT videos, MediaPipe and RTMW-x+WiLoR, original and mirrored...
"%EV%" tools\eval\run.py track --subset eval_runs\subset_certh_v2.json --split holdout --run final_mp --browser chrome
"%EV%" tools\eval\run.py track --subset eval_runs\subset_certh_v2.json --split holdout --run final_rtmw_wilor --rtmw --wilor --browser chrome
"%EV%" tools\eval\run.py track --subset eval_runs\subset_certh_v2_flip.json --split holdout --run final_mp_flip --browser chrome
"%EV%" tools\eval\run.py track --subset eval_runs\subset_certh_v2_flip.json --split holdout --run final_rtmw_wilor_flip --rtmw --wilor --browser chrome
if not exist eval_runs\final_mp_flip\job.json (echo  STOPPED: the mirrored videos were not tracked - send me the text above. & pause & goto menu)
if not exist eval_runs\final_rtmw_wilor_flip\job.json (echo  STOPPED: the mirrored videos were not tracked - send me the text above. & pause & goto menu)
echo  4/7 new 3D arms on all four...
for %%R in (final_mp final_rtmw_wilor final_mp_flip final_rtmw_wilor_flip) do (
  "%EV%" tools\eval\relift.py %%R --profile signer --no-yaw --depth-smooth 2
  copy /y "eval_runs\%%R\metrics\summary.json" "%O%\%%R_track.json" >nul
  copy /y "eval_runs\%%R\manifest.json" "%O%\%%R_manifest.json" >nul
)
echo  5/7 mirror test, old vs new arms...
"%EV%" tools\eval\stability.py final_mp final_mp_flip --flip > "%O%\stab_mp_old.json"
"%EV%" tools\eval\stability.py final_mp_lift_noyaw_signer_ds2 final_mp_flip_lift_noyaw_signer_ds2 --flip > "%O%\stab_mp_lift.json"
"%EV%" tools\eval\stability.py final_rtmw_wilor final_rtmw_wilor_flip --flip > "%O%\stab_rtmw_old.json"
"%EV%" tools\eval\stability.py final_rtmw_wilor_lift_noyaw_signer_ds2 final_rtmw_wilor_flip_lift_noyaw_signer_ds2 --flip > "%O%\stab_rtmw_lift.json"
echo  6/7 the avatar playing the holdout clips, old vs new arms (RTMW-x+WiLoR)...
for %%R in (final_rtmw_wilor final_rtmw_wilor_lift_noyaw_signer_ds2) do (
  "%EV%" tools\eval\export_clips.py %%R
  "%EV%" tools\eval\run.py rig --library eval_runs\lib_%%R --run rigf_%%R --browser chrome
  copy /y "eval_runs\rigf_%%R\metrics\summary.json" "%O%\rig_%%R.json" >nul
)
echo  7/7 paired comparison of the two trackers...
"%EV%" tools\eval\compare.py final_mp final_rtmw_wilor --out "%O%\compare_trackers.md"
echo.
echo  Done. Send me ALL the files in %O%
explorer "%O%"
goto menu
:latency
set "A="
set /p "A=  Recording of a Greek lecture (mp3/mp4/wav), drag it here: "
set "A=%A:"=%"
if not exist "%A%" (echo  File not found. & goto menu)
if not exist eval_runs mkdir eval_runs
server\.venv\Scripts\python.exe tools\eval\phase6\live_latency.py "%A%" --seconds 300 --out eval_runs\latency_mypc.json
echo.
echo  Done. Send me eval_runs\latency_mypc.json
goto menu
:research
rem Research ideas 1 and 3. Reads your library and models; writes eval_runs only. Resumes if interrupted.
set "O=eval_runs\research_send"
if not exist "%O%" mkdir "%O%"
set "LA=--profile run --no-yaw --depth-smooth 2"
echo  1/7 RTMW3D-x model, one-time download (~400 MB)...
"%EV%" server\models.py rtmw3d || (echo  STOPPED: the download failed - send me the text above. & pause & goto menu)
echo  2/7 rendering 60 library signs on the avatar (the 16 of option 9 plus 44 new)...
"%EV%" tools\eval\run.py render --library server\signs --per-kind 30 --size 640x480 --run loop_pc2 --browser chrome
"%EV%" tools\eval\loop.py videos loop_pc2
if not exist eval_runs\subset_loop_pc2_videos.json (echo  STOPPED: rendering failed - send me the text above. & pause & goto menu)
echo  3/7 tracking them: RTMW-x + WiLoR + RTMW3D-x depth...
"%EV%" tools\eval\run.py track --subset eval_runs\subset_loop_pc2_videos.json --run loop_pc2_r3d --rtmw --wilor --rtmw3d --browser chrome
"%EV%" tools\eval\loop.py combine loop_pc2 loop_pc2_r3d
if not exist eval_runs\loop_pc2_r3d_loop\metrics\summary.json (echo  STOPPED: tracking failed - send me the text above. & pause & goto menu)
echo  4/7 does RTMW3D know which way an arm points? (checked against the truth)
"%EV%" tools\eval\z3d_check.py loop_pc2_r3d_loop > "%O%\z3d_check.json"
echo  5/7 idea 1: arms with today's depth evidence vs RTMW3D's sign vs RTMW3D's sign and size...
"%EV%" tools\eval\relift.py loop_pc2_r3d_loop %LA%
"%EV%" tools\eval\relift.py loop_pc2_r3d_loop %LA% --cue rtmw3d
"%EV%" tools\eval\relift.py loop_pc2_r3d_loop %LA% --cue rtmw3d --fuse3d
"%EV%" tools\eval\relift.py loop_pc2_r3d_loop %LA% --cue both --fuse3d
set "B=loop_pc2_r3d_loop_lift_noyaw_run_ds2"
for %%V in (%B% %B%_rtmw3d %B%_rtmw3d_f3d %B%_both_f3d) do copy /y "eval_runs\%%V\metrics\summary.json" "%O%\%%V.json" >nul
"%EV%" tools\eval\compare.py %B% %B%_rtmw3d --out "%O%\cmp_sign.md"
"%EV%" tools\eval\compare.py %B% %B%_rtmw3d_f3d --out "%O%\cmp_sign_size.md"
"%EV%" tools\eval\compare.py %B% %B%_both_f3d --out "%O%\cmp_both_size.md"
echo  6/7 idea 3: handshape priors (hold, symmetry) on the same hands...
for %%H in ("" "--hand-hold 2" "--hand-sym 0.3") do "%EV%" tools\eval\relift.py loop_pc2_r3d_loop --no-lift --refine %%~H
for %%V in (hh2 hs0.3) do "%EV%" tools\eval\compare.py loop_pc2_r3d_loop_hands_ref loop_pc2_r3d_loop_hands_ref_%%V --out "%O%\cmp_hands_%%V.md"
echo  7/7 speed of the extra model...
"%EV%" -c "import json,glob,statistics as S;v=[r['ms']['rtmw3d'] for f in glob.glob('eval_runs/loop_pc2_r3d/raw/*.json') for r in json.load(open(f)).get('raws',[]) if r.get('ms',{}).get('rtmw3d')];print(json.dumps({'frames':len(v),'ms_median':S.median(v) if v else None}))" > "%O%\rtmw3d_speed.json"
copy /y eval_runs\loop_pc2_r3d_loop\metrics\summary.json "%O%\loop_pc2_r3d_loop.json" >nul
echo.
echo  Done. Send me ALL the files in %O%
explorer "%O%"
goto menu
:cmp
set /p "A=  Baseline run name: "
set /p "B=  Candidate run name: "
"%EV%" tools\eval\compare.py %A% %B% --out eval_runs\compare_%A%_vs_%B%.md
goto menu
