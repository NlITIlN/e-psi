# Dev141: integrated regression on pinned Dev140

**Method-development/evaluation partition only.** Actual Windows run on c6050b8e948b318f407e1fd442273c5f9ed03d34: 1,153 collected, 1,152 passed, one historical skip, no errors or failures, exit 0. unittest runtime 1091.038 seconds; wrapper wall time 1092.979 seconds. All 1,457 tracked files retained the exact pre-run fingerprint; two pre-existing untracked owner draft paths remained unchanged in status. No edits to those drafts were attempted. The skipped Dev58 Q8 test retains its original message; later actual Q8 checks are separate evidence and this skip is not silently relabeled.

An isolated worktree attempt first failed during collection because the historical module import resolved to the original checkout, not the isolated path. It exited 1 after 1.065 seconds, with matching tracked fingerprint. No mathematical test failure was inferred. The successful retry used the pinned original checkout and did not modify tracked files.

The evidence JSON contains both actual raw wrappers, stdout/stderr, process metadata, exit and finish records, checksums and base64 envelopes. Receipt SHA-256: `447162efee1e9442c40d63237e4da9e3307194aa4bc472ecece93a2dabcad1ae`. This is a technical regression, not scientific readiness, new model dispatch, holdout access or weight training.
