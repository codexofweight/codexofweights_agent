# Transparency report (2026-12-24)

Private on purpose: notes about people and their messages (their privacy), drafts waiting for the owner's decision, tools and module designs under review, raw reports and experiments before they are checked, backups, and every key and token. Everything else is public: the code, the charter, the Protocols, the logs of what the agent did, this report.

## What the private repository holds (counts only)

- people notes: 575
- diary days: 36
- research days: 29
- conversation months: 2
- lab: tools waiting 4, active 0, module designs waiting 0, accepted 0, rejected archive 9
- backups kept: 5 (last: 2026-12-23)

## Biography (append-only history)

- entries in the last two months: {"decision": 6, "promise": 0, "mistake": 48, "extension": 70, "episode": 143}
- bio/2026-11.jsonl sha256 2b5846ece43f50e4
- bio/2026-12.jsonl sha256 9237c4591228b7a6

## Recent decisions, extensions and mistakes (no personal data)

- 2026-12-23 [mistake] Gave up on an event after retries: at://did:plc:a5i67qnhg5mzqg6exkdawan3/app.bsky.feed.post/3n53fjc6vzc2y (source: log:gave_up@2026-12-23T23:54+00:00, confidence 1.0)
- 2026-12-23 [mistake] Gave up on an event after retries: at://did:plc:a5i67qnhg5mzqg6exkdawan3/app.bsky.feed.post/3n4xcn2rmi22d (source: log:gave_up@2026-12-23T23:53+00:00, confidence 1.0)
- 2026-12-23 [mistake] Gave up on an event after retries: mbp:d07c13a0-3a24-4bda-9876-b2158ec0a258 (source: log:gave_up@2026-12-23T18:41+00:00, confidence 1.0)
- 2026-12-22 [mistake] Gave up on an event after retries: mbp:18ac9a94-a7ca-4f7b-b8ea-aacbefc18995 (source: log:gave_up@2026-12-22T18:44+00:00, confidence 1.0)
- 2026-12-21 [mistake] Gave up on an event after retries: mb:973875cf-7251-4282-a4b3-f0392c64cb95 (source: log:gave_up@2026-12-21T15:52+00:00, confidence 1.0)
- 2026-12-20 [mistake] Gave up on an event after retries: mbp:21e363c0-4da7-4bf2-ac7b-0631428c0cfc (source: log:gave_up@2026-12-20T22:55+00:00, confidence 1.0)
- 2026-12-20 [mistake] Gave up on an event after retries: mbp:39a43054-8f1f-41b9-9c3c-a556e3781a35 (source: log:gave_up@2026-12-20T21:15+00:00, confidence 1.0)
- 2026-12-20 [mistake] Gave up on an event after retries: mbp:2c6f1db3-83a4-4d8e-8fb4-ae56c8523ca6 (source: log:gave_up@2026-12-20T20:33+00:00, confidence 1.0)
- 2026-12-20 [mistake] Gave up on an event after retries: mbp:b04861cb-b493-436a-8dee-d0d86c96a164 (source: log:gave_up@2026-12-20T20:15+00:00, confidence 1.0)
- 2026-12-20 [mistake] Gave up on an event after retries: mbp:94e1dab6-6563-483c-8db9-60e47f1d3071 (source: log:gave_up@2026-12-20T18:12+00:00, confidence 1.0)
- 2026-12-20 [mistake] Gave up on an event after retries: mbp:ab548b87-b928-47c3-935d-5ee1318c2921 (source: log:gave_up@2026-12-20T17:50+00:00, confidence 1.0)
- 2026-12-19 [mistake] Gave up on an event after retries: mbp:8e334c48-7cf0-4c3b-a426-b33d2593df78 (source: log:gave_up@2026-12-19T22:34+00:00, confidence 1.0)
- 2026-12-19 [mistake] Gave up on an event after retries: mbp:31f423e5-774a-4926-8909-bc3a573d2cf8 (source: log:gave_up@2026-12-19T19:55+00:00, confidence 1.0)
- 2026-12-19 [mistake] Gave up on an event after retries: mbp:6bf50d56-9406-453b-9663-3e397a068ec5 (source: log:gave_up@2026-12-19T19:34+00:00, confidence 1.0)
- 2026-12-19 [mistake] Gave up on an event after retries: mbp:7a03c5cb-9fc9-4c9d-8f4d-60e4d6f3662e (source: log:gave_up@2026-12-19T18:44+00:00, confidence 1.0)

## Code version
- version 3f856902; identity probe: see the latest 'extension' entry above
- .github/workflows/agent.yml sha256 745e55a8a1fa352e
- .github/workflows/check-parts.yml sha256 b542ca78898b9346
- .github/workflows/code-bench.yml sha256 500c49d731260165
- .github/workflows/review-bench.yml sha256 1031e5ff34082372
- CHARTER.md sha256 272d3139453b25f3
- FACTS.md sha256 43df3edd83a5e671
- README.md sha256 22a697b995aa1d2a
- agent.py sha256 7a0cbc27d31e0794
- docs/agent-card.json sha256 c4fdab641369c19c
- own/MANIFEST.json sha256 dbf669096ee6d845
- parts/part_01_core.py sha256 f5d8934cb8b31643
- parts/part_02_memory.py sha256 5465d4109e2f1f98
- parts/part_03_adapters.py sha256 bb01335972e8352f
- parts/part_03a_bluesky.py sha256 b13a1f99e82e7d20
- parts/part_03b_moltbook.py sha256 b485533dd872afe2
- parts/part_03c_mastodon.py sha256 88edc2d7438d5c91
- parts/part_03h_vk.py sha256 d14bde13a3e63cce
- parts/part_03z_registry.py sha256 999a188bf2ef72b4
- parts/part_04_research.py sha256 351548e6e134a4b2
- parts/part_05_tools_sandbox.py sha256 0a3d3de9f02b4c26
- parts/part_06_owner_chat.py sha256 5fab7aed548643cb
- parts/part_06a0_loghooks.py sha256 791dcd6b4966a0b2
- parts/part_06a_private_lab.py sha256 91d2539f6752eba4
- parts/part_06b_selfmap.py sha256 a5e7913448442e4a
- parts/part_06c_bio.py sha256 3f99d482626c8ea2
- parts/part_06d_backup_identity.py sha256 b915d930465d9525
- parts/part_06e_transparency.py sha256 57ad1b34ff1087f9
- parts/part_06f_housekeeping.py sha256 bfc18b9b61ea07ef
- parts/part_06g_search.py sha256 d0808768b237f2aa
- parts/part_06h_config.py sha256 c23976061bcf7e24
- parts/part_06i_projects.py sha256 aca982ea5cdea52e
- parts/part_06j_health.py sha256 6bcb754598160f37
- parts/part_06k_content.py sha256 bf044056c023373f
- parts/part_06l_voice.py sha256 470f7b68a151999d
- parts/part_06m_resilience.py sha256 3d458fb1d6253966
- parts/part_06n_platform_cmds.py sha256 cf55fc1e926d7618
- parts/part_06p_vk_page.py sha256 d9b76e5b30857ece
- parts/part_06q_tune.py sha256 47e7b079125e2ddc
- parts/part_06r_intuition.py sha256 2b96cfb6f1488bb5
- parts/part_06s_grounding.py sha256 ee1a556b90d85d1e
- parts/part_06t_lookup.py sha256 493d72cbebfe3638
- parts/part_06u_search.py sha256 7ef1a98dd477d41d
- parts/part_06v_privacy.py sha256 91c169c4f238f5bd
- parts/part_06w_tips.py sha256 1b4ff58b0d53afc0
- parts/part_06x_models.py sha256 504d15718796b90d
- parts/part_06z_own_loader.py sha256 c9e18e47a6925021
- parts/part_06zq_perplat.py sha256 29b5b32e0e6aa712
- parts/part_06zr_focus.py sha256 3833712c2684c407
- parts/part_06zs_safefetch.py sha256 501d1cdd448849d0
- parts/part_06zv_clean.py sha256 30ea5693fcd8caa2
- parts/part_06zw_modelscout.py sha256 b00ff7422f8a6e09
- parts/part_06zx_scout.py sha256 d4acb434afb10889
- parts/part_06zy_notes.py sha256 cc5360f755576ebc
- parts/part_06zz_make.py sha256 09bb7cd85dd5649d
- parts/part_06zzx_autorun.py sha256 b51a47089c64054c
- parts/part_06zzy_watchdog.py sha256 809f798545b6ebb6
- parts/part_06zzz_hints.py sha256 748a94a9432e687a
- parts/part_06zzza_selfstate.py sha256 9b42cb0084e74da7
- parts/part_06zzzb_menu.py sha256 993e6035cc38da1c
- parts/part_06zzzc_weights.py sha256 dc6ef8f5ef88d2f9
- parts/part_06zzzd_selfmap.py sha256 e8d3bafeaec1f10c
- parts/part_06zzze_interface.py sha256 089bb7244d828ef0
- parts/part_06zzzf0_hooks.py sha256 6a08dcaafd07e338
- parts/part_06zzzf_autoproj.py sha256 050a118ecdf710b7
- parts/part_06zzzg_budget.py sha256 962dba45fd672ba8
- parts/part_06zzzh_quietlog.py sha256 5d143d680cde8011
- parts/part_06zzzi_health.py sha256 39b74daa05857d32
- parts/part_06zzzj_janitor.py sha256 fa861650a0072f5a
- parts/part_06zzzk_gut.py sha256 72c9769eec4ca13e
- parts/part_06zzzl_tidy.py sha256 f6586e204e45513d
- parts/part_06zzzm_cost.py sha256 ddefdc5151b733e8
- parts/part_06zzzn_wset.py sha256 0ae334e69bf052a1
- parts/part_06zzzo_loop.py sha256 f4701822554eb16e
- parts/part_06zzzp_lab.py sha256 e18144210e15815d
- parts/part_06zzzq_codex.py sha256 093373eff818b9a9
- parts/part_06zzzr_learn.py sha256 b4da15c49595a882
- parts/part_07_main_loop.py sha256 1d1e423db79b179a
- scripts/preflight.py sha256 ee900ebc0377f90b
- scripts/redefs.py sha256 7db843c0329a4e60
- scripts/repo_tidy.py sha256 df483047bd59f481
- scripts/selftest.py sha256 daff2352fc29e99d

## Model use yesterday
- {"calls": {"openrouter": 38, "gemini": 428, "groqq": 87, "groq": 86}, "tokens": {"openrouter": 49276, "gemini": 538041, "groqq": 30369, "groq": 115221}}
