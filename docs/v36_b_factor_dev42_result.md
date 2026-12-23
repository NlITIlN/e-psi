# B42 local matched one-factor diagnostic: observed results
Frozen before inference at 933f1fd. All 72/72 calls completed on MSI, raw HTTP response replay, no technical stops, all numeric; four groups of18. Baseline B39 retained.
| Model / factor | Grid valid | Exact rounded oracle | Matched absolute grid error improved / worsened / unchanged |
|---|---:|---:|---:|
|1.7B grid-only|18/18|6/18|7/4/7|
|8B grid-only|18/18|0/18|0/0/18|
|1.7B supplied likelihoods|14/18|0/18|13/5/0|
|8B supplied likelihoods|18/18|0/18|5/12/1|
All six matches are 1.7B C1 (baseline constant .44 off-grid; grid-only .40 all seeds). No exact true-arm success among any of 48 T+/T- probe calls. 8B grid-only gives identical 18 displayed values. Supplied likelihoods (7/16,1/16,9/16,15/16) reduce the mean absolute distance to the rounded target by 17/200 for 1.7B, yet increase it by 2/45 for 8B. Exact posterior error change is -6709/71400 and +2/45 respectively. 1.7B stats T- four .25, two .45; 8B stats T- three .65, three .60 (seed1 .65,2 .65,3 .60,4 .65,5 .60,6 .60). 8B C1 .65 in all six stats calls, worse than .60 baseline. Thus syntax can improve one control and supplying exact likelihoods does not guarantee a correct update. Wording and context changed, so no unique internal cause is inferred. No full 9-arm gate, model ranking, population inference or training. Exact receipt 3a06062c30f4368471e5ef94f294f05200c17652b5e0435c052edfb936b87f47.