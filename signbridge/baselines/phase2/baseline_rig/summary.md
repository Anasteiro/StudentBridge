# baseline_rig (rig)

120 of 120 items measured, 0 failed.

| metric | n | median | mean | p90 | unit | meaning |
|---|---|---|---|---|---|---|
| wrist_err | 120 | 0.1878 | 0.2644 | 0.4973 | avatar shoulder widths | avatar wrist vs the wrist target while signing (arm not hanging), production easing |
| wrist_err_p95 | 120 | 0.4807 | 0.5442 | 0.8332 | avatar shoulder widths | 95th percentile of the same |
| wrist_err_geo | 120 | 0.0458 | 0.1565 | 0.421 | avatar shoulder widths | the same with easing switched off: the error left by limits, reach and body collisions alone |
| rest_err_geo | 23 | 0.7595 | 0.7597 | 0.8574 | avatar shoulder widths | hanging (resting) arms only: avatar wrist vs target with easing off |
| geo_bad | 120 | 0.1958 | 0.4359 | 1.0 | 0-1 | share of frames where, with easing off, the wrist misses its target by over 0.1 shoulder widths |
| lag_ms | 88 | 83.3333 | 80.5871 | 108.3333 | ms | delay of the avatar wrist behind its target (best-matching shift) |
| amp_ratio | 88 | 0.9998 | 1.018 | 1.3705 | ratio | path length of the avatar wrist / path length of its target |
| palm_n_err | 120 | 6.7608 | 8.3502 | 14.4176 | degrees | angle between the avatar's palm normal and the target's |
| palm_f_err | 120 | 7.2309 | 8.4862 | 14.236 | degrees | angle between the avatar's hand direction (wrist to middle knuckle) and the target's |
| finger_err | 120 | 12.4961 | 14.5508 | 25.5142 | degrees | mean angle between each avatar finger bone and its target segment, production easing |
| finger_err_geo | 120 | 5.4921 | 7.5922 | 14.0974 | degrees | the same with easing off: finger limits and solver alone |
| thumb_err_geo | 120 | 0.004 | 0.1359 | 0.2648 | degrees | the same, thumb bones only |
| clamp_reach | 120 | 0.0 | 0.0005 | 0.0 | 0-1 | share of frames whose wrist target lies beyond the avatar's reach (99.5 %) |
| clamp_close | 120 | 0.0 | 0.0101 | 0.0 | 0-1 | share of frames whose wrist target lies inside 25 % of reach |
